import { createHmac, timingSafeEqual } from 'node:crypto';
import { redisClient } from './submissions.mjs';
import { validId } from './admin-store.mjs';
import { verifiedAccount } from './project-account.mjs';
import { CONTRIBUTOR_MINIMUM, DAILY_POINT_CAP, boostVotes, scoreReview } from '../src/lib/feedback-score.mjs';
import { DiscussionError, ensureIdentity, guardPost, postComment, readJson, resolveSubject } from './discussions.mjs';
import { inLaunchBatch } from '../src/lib/launch-calendar.mjs';
import { COMMUNITY_STATUSES, communityProgress, publicReputation } from '../src/lib/reputation.mjs';
import { awardReputation, readReputation, equipAchievement, contributorBoard, pointsTotalKey, pointsLedgerKey } from './reputation-store.mjs';
import { bumpStat } from './launch-score.mjs';

// Visit → comment → points.
// 1. "Visit" asks for a signed, stateless token bound to the project and visitor.
// 2. On return, a signed-in visitor can leave one comment; it is posted to the
//    project's discussion like any other comment (the maker is notified).
// 3. A specific comment after 20s+ on the product earns points once per project.
//    Points earned in the last seven days lift the commenter's own launch.
const WEEK = 7 * 86_400_000;
const TOKEN_MAX_AGE = 6 * 3_600_000;
export { pointsTotalKey, pointsLedgerKey };

// KEYS: award marker, daily counter, ledger, total, first-feedback marker.
// ARGV: points, now, member, cap, contributor minimum.
// Returns {awarded, total, bonus}. awarded 0 = already rewarded, -1 = daily cap.
// The bonus is granted once per account, only while lifetime points are still
// under Contributor, and only with room left in the daily cap.
export const AWARD = `
if redis.call('EXISTS',KEYS[1])==1 then return {0,tonumber(redis.call('GET',KEYS[4]) or '0'),0} end
local used=tonumber(redis.call('GET',KEYS[2]) or '0')
local base=tonumber(ARGV[1])
local total0=tonumber(redis.call('GET',KEYS[4]) or '0')
local goal=tonumber(ARGV[5])
local room=tonumber(ARGV[4])-used
local baseAward=math.min(base,math.max(room,0))
if baseAward<=0 then return {-1,total0,0} end
local bonus=0
if redis.call('EXISTS',KEYS[5])~=1 and total0<goal then
  bonus=math.min(math.max(0,goal-(total0+baseAward)),room-baseAward)
end
if bonus>0 then
  if not redis.call('SET',KEYS[5],'1','NX') then bonus=0 end
elseif total0+baseAward>=goal then redis.call('SET',KEYS[5],'1','NX') end
local points=baseAward+bonus
redis.call('SET',KEYS[1],ARGV[2])
redis.call('INCRBY',KEYS[2],points); redis.call('EXPIRE',KEYS[2],172800)
redis.call('ZADD',KEYS[3],ARGV[2],ARGV[3]..':'..points)
redis.call('ZREMRANGEBYSCORE',KEYS[3],'-inf',tonumber(ARGV[2])-31536000000)
local total=redis.call('INCRBY',KEYS[4],points)
return {points,total,bonus}`;

const sign = (secret, value) => createHmac('sha256', secret).update(value).digest('base64url');
export function visitToken(secret, project, visitor, now = Date.now()) {
  const payload = Buffer.from(JSON.stringify({ p: project, t: now })).toString('base64url');
  return `${payload}.${sign(secret, `${payload}.${visitor}`)}`;
}
export function visitSeconds(secret, token, project, visitor, now = Date.now()) {
  if (typeof token !== 'string' || token.length > 400) return 0;
  const [payload, signature, extra] = token.split('.');
  if (!payload || !signature || extra !== undefined) return 0;
  const expected = Buffer.from(sign(secret, `${payload}.${visitor}`));
  const given = Buffer.from(signature);
  if (expected.length !== given.length || !timingSafeEqual(expected, given)) return 0;
  let data;
  try { data = JSON.parse(Buffer.from(payload, 'base64url').toString('utf8')); } catch { return 0; }
  const age = now - Number(data?.t);
  if (data?.p !== project || !Number.isFinite(age) || age < 0 || age > TOKEN_MAX_AGE) return 0;
  return Math.floor(age / 1000);
}

// Sum of points from ledger members "<project>:<uuid>:<points>" in the last week.
export async function recentPoints(redis, account, now = Date.now()) {
  const members = await redis(['ZRANGEBYSCORE', pointsLedgerKey(account), now - WEEK, now]);
  return (Array.isArray(members) ? members : []).reduce((sum, member) => sum + (Number(String(member).split(':').pop()) || 0), 0);
}

// Read the rolling point totals in one Redis round trip, reusing a maker's
// balance when several projects on the page belong to the same account.
const DIRECTORY_POINTS = `
local out, balances = {}, {}
for i = 5, #ARGV do
  local points, label, lifetime = 0, '', 0
  local raw = redis.call('GET', 'digivated:submission:'..ARGV[i])
  if raw then
    local ok, project = pcall(cjson.decode, raw)
    local owner = ok and type(project) == 'table' and project.accountId
    if type(owner) == 'string' and owner ~= '' then
      if ARGV[4] == '1' then
        lifetime = tonumber(redis.call('GET','digivated:points:total:'..owner) or '0')
        label = redis.call('GET','digivated:reputation:label:'..owner) or ''
      end
      if balances[owner] == nil then
        local sum = 0
        if ARGV[3] == 'lifetime' then
          sum = tonumber(redis.call('GET', 'digivated:points:total:'..owner) or '0')
        else
          for _, entry in ipairs(redis.call('ZRANGEBYSCORE', 'digivated:points:ledger:'..owner, ARGV[1], ARGV[2])) do
            sum = sum + (tonumber(string.match(entry, ':(%d+)$')) or 0)
          end
        end
        balances[owner] = sum
      end
      points = balances[owner]
    end
  end
  out[#out + 1] = ARGV[4] == '1' and { lifetime, label, points } or points
end
return out`;

export async function withProjectBoosts(redis, items, now = Date.now(), fresh = false, reputationBoost = false, showStatus = false) {
  const eligible = new Set(items.filter(item => !fresh || !inLaunchBatch(item, 'current', now)).map(item => item.id));
  const ids = showStatus ? items.map(item => item.id) : [...eligible];
  if (!ids.length) return items;
  try {
    const rows = await redis(['EVAL', DIRECTORY_POINTS, 0, now - WEEK, now, reputationBoost ? 'lifetime' : 'rolling', showStatus ? '1' : '0', ...ids]);
    if (!Array.isArray(rows) || rows.length !== ids.length) return items;
    if (showStatus) {
      const metadata = new Map(ids.map((id, index) => [id, rows[index]]));
      return items.map(item => {
        const [points, label, rolling] = metadata.get(item.id);
        const reputation = publicReputation(points, label);
        const boost = reputationBoost && eligible.has(item.id)
          ? COMMUNITY_STATUSES.findLast(status => status.minimum <= Number(points))?.boost || 0 : 0;
        const legacyBoost = !reputationBoost && eligible.has(item.id) ? boostVotes(rolling) : 0;
        return { ...item, ...(legacyBoost ? { directoryBoost: legacyBoost } : {}), ...(reputation.status !== 'Newcomer' ? { reputation } : {}), ...(boost ? { reputationBoost: boost } : {}) };
      });
    }
    if (reputationBoost) {
      const boosts = new Map(ids.map((id, index) => [id,
        COMMUNITY_STATUSES.findLast(status => status.minimum <= Number(rows[index]))?.boost || 0,
      ]));
      return items.map(item => boosts.has(item.id) ? { ...item, reputationBoost: boosts.get(item.id) } : item);
    }
    const boosts = new Map(ids.map((id, index) => [id, boostVotes(rows[index])]));
    return items.map(item => boosts.get(item.id) > 0 ? { ...item, directoryBoost: boosts.get(item.id) } : item);
  } catch { return items; }
}

export function makeFeedbackPointsHandler(deps = {}) {
  return async (req, res) => {
    res.setHeader('Content-Type', 'application/json; charset=utf-8');
    res.setHeader('Cache-Control', 'private, no-store');
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('Vary', 'Authorization');
    const send = (status, body) => { res.statusCode = status; res.end(JSON.stringify(body)); };
    try {
      if (!['GET', 'POST'].includes(req.method)) { res.setHeader('Allow', 'GET, POST'); return send(405, { error: 'Method not allowed.' }); }
      const env = deps.env || process.env;
      const fetcher = deps.fetcher || fetch;
      const url = new URL(req.url, 'https://digivated.invalid');
      if (url.pathname !== '/api/feedback-points') return send(404, { error: 'Not found.' });
      if (!deps.redis && (!env.SUBMISSIONS_REDIS_REST_URL || !env.SUBMISSIONS_REDIS_REST_TOKEN)) return send(503, { error: 'Points are temporarily unavailable.' });
      const redis = deps.redis || redisClient(env);
      const account = req.headers.authorization ? await (deps.verifyAccount || verifiedAccount)(req, env, fetcher) : null;
      const now = deps.now ? deps.now() : Date.now();

      if (req.method === 'GET') {
        if (url.searchParams.get('action') === 'leaders' && env.DIGIVATED_REPUTATION === '1') {
          const period = url.searchParams.get('period') || 'weekly';
          if (!['weekly', 'monthly', 'all'].includes(period)) return send(400, { error: 'Choose a leaderboard period.' });
          return send(200, { items: await contributorBoard(redis, period, now) });
        }
        if (url.searchParams.get('action') !== 'me') return send(404, { error: 'Not found.' });
        if (!account) return send(401, { error: 'Sign in to see your points.' });
        const [total, week] = await Promise.all([redis(['GET', pointsTotalKey(account.id)]), recentPoints(redis, account.id, now)]);
        if (env.DIGIVATED_REPUTATION !== '1') return send(200, { total: Number(total || 0), week });
        return send(200, { total: Number(total || 0), week, reputation: publicReputation(total), ...await readReputation(redis, account.id) });
      }

      guardPost(req, env);
      const body = await readJson(req, 4096);
      if (body.action === 'equip-achievement' && env.DIGIVATED_REPUTATION === '1') {
        if (!account) return send(401, { error: 'Sign in to equip a label.' });
        if (!await equipAchievement(redis, account.id, body.label)) return send(400, { error: 'Unlock this label before equipping it.' });
        return send(200, { label: body.label });
      }
      const id = body.id;
      const subject = validId(id) ? await resolveSubject(redis, 'project', id) : null;
      if (!subject) return send(404, { error: 'This project is not available.' });
      const ip = req.headers['x-real-ip'];
      if (!deps.redis && (env.VERCEL !== '1' || typeof ip !== 'string' || !ip)) return send(503, { error: 'This action is temporarily unavailable.' });
      const secret = env.SUBMISSIONS_REDIS_REST_TOKEN || 'test-only';
      const visitor = createHmac('sha256', secret).update(`project:${id}:${ip || 'fixture'}`).digest('hex');

      if (body.action === 'visit') {
        // Maker stats: one counted visit per visitor per project per day.
        try { if (await redis(['SET', `digivated:stats:visit-seen:${visitor}:${new Date(now).toISOString().slice(0, 10)}`, '1', 'NX', 'EX', 86400]) === 'OK') await bumpStat(redis, id, 'visits', now); } catch { /* Stats are optional. */ }
        return send(200, { token: visitToken(secret, id, visitor, now) });
      }
      if (body.action !== 'review') return send(400, { error: 'Unknown action.' });
      if (!account) return send(401, { error: 'Sign in to leave a comment.' });
      if (body.company) return send(400, { error: 'Check the form and try again.' });

      const identity = await ensureIdentity(redis, account, body.displayName);
      const entry = await postComment(redis, { subject, account, identity, body: body.comment, now, extra: { visitReview: true } });
      const seconds = visitSeconds(secret, body.token, id, visitor, now);
      const score = scoreReview({ comment: entry.body, seconds });
      const result = { ok: true, commentId: entry.id, href: `${subject.href}#comment-${entry.id}`, points: 0 };
      if (account.id === subject.ownerId || (env.DIGIVATED_REPUTATION === '1' && !subject.ownerId && subject.ownerEmail === account.email)) return send(201, { ...result, reason: 'own-project' });
      if (!score.useful) return send(201, { ...result, reason: 'not-specific' });
      if (!score.visited) return send(201, { ...result, reason: 'short-visit' });
      const day = new Date(now).toISOString().slice(0, 10);
      const keys = [`digivated:points:award:${account.id}:${id}`, `digivated:points:day:${account.id}:${day}`,
        pointsLedgerKey(account.id), pointsTotalKey(account.id), `digivated:points:first:${account.id}`];
      let award;
      if (env.DIGIVATED_REPUTATION === '1') {
        const reason = 'meaningful';
        const fingerprint = sign(secret, entry.body.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim());
        const launchAge = now - Date.parse(subject.publishedAt);
        award = await awardReputation(redis, { accountId: account.id, projectId: id, commentId: entry.id, reason,
          marker: keys[0], duplicate: `digivated:reputation:review:${account.id}:${fingerprint}`, now, launch: launchAge >= 0 && launchAge < WEEK,
          ownerBucket: subject.ownerId || sign(secret, subject.ownerEmail || subject.id),
          networkBucket: sign(secret, `reputation:${ip || 'fixture'}`),
        });
      } else {
        award = await redis(['EVAL', AWARD, 5, ...keys, score.points, now, `${id}:${entry.id}`, DAILY_POINT_CAP, CONTRIBUTOR_MINIMUM]);
      }
      const [awarded, total, bonusAwarded] = award;
      const points = Math.max(0, Number(awarded) || 0);
      const bonus = Math.max(0, Number(bonusAwarded) || 0);
      const updated = Number(total) || 0;
      const previous = communityProgress(updated - points).current;
      const current = communityProgress(updated).current;
      const upgrade = env.DIGIVATED_REPUTATION === '1' && current !== previous ? publicReputation(updated) : null;
      return send(201, { ...result, points, total: updated, ...(bonus ? { bonus } : {}), ...(upgrade ? { upgrade } : {}), reason: points ? 'awarded' : Number(awarded) < 0 ? 'daily-cap' : 'already-rewarded' });
    } catch (error) {
      if (error instanceof DiscussionError) return send(error.status, { error: error.message, ...error.extra });
      return send(503, { error: 'This action is temporarily unavailable. Please try again later.' });
    }
  };
}
