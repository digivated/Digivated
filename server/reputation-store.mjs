import { isPublicProfile } from './profile-visibility.mjs';
import { loadCreatorSlugMap } from './slug-index.mjs';
import { creatorPath } from '../src/lib/public-slug.mjs';
import { COMMUNITY_STATUSES, REPUTATION_ACHIEVEMENTS, REPUTATION_AWARDS, communityWeek, publicReputation } from '../src/lib/reputation.mjs';
import { CONTRIBUTOR_MINIMUM, DAILY_POINT_CAP } from '../src/lib/feedback-score.mjs';

export const pointsTotalKey = id => `digivated:points:total:${id}`;
export const pointsLedgerKey = id => `digivated:points:ledger:${id}`;
const statsKey = id => `digivated:reputation:stats:${id}`;
const labelKey = id => `digivated:reputation:label:${id}`;
const boardKey = period => `digivated:reputation:board:${period}`;

// All writes for an award, its contributors' statistics and its audit entries run together.
const AWARD = `
local total=tonumber(redis.call('GET',KEYS[1]) or '0')
if redis.call('EXISTS',KEYS[4])==1 or redis.call('EXISTS',KEYS[5])==1 then return {0,total,0} end
local used=tonumber(redis.call('GET',KEYS[3]) or '0')
if ARGV[5]=='challenge' and redis.call('SCARD',KEYS[15])<3 then return {-2,total,0} end
local base=tonumber(ARGV[1])
local goal=tonumber(ARGV[16])
local room=tonumber(ARGV[2])-used
if room<=0 or base>room then return {-1,total,0} end
local bonus=0
if redis.call('EXISTS',KEYS[19])~=1 and total<goal then
  bonus=math.min(math.max(0,goal-(total+base)),room-base)
end
local points=base+bonus
if ARGV[15]=='1' then
  local pairCount=tonumber(redis.call('GET',KEYS[17]) or '0')
  local networkCount=tonumber(redis.call('GET',KEYS[18]) or '0')
  if pairCount>=2 or networkCount>=20 then return {-3,total,0} end
  redis.call('INCR',KEYS[17])
  redis.call('EXPIRE',KEYS[17],172800)
  redis.call('INCR',KEYS[18])
  redis.call('EXPIRE',KEYS[18],172800)
end
if bonus>0 then
  if not redis.call('SET',KEYS[19],'1','NX') then bonus=0; points=base end
elseif total+base>=goal then redis.call('SET',KEYS[19],'1','NX') end
redis.call('SET',KEYS[4],ARGV[3])
if KEYS[4]~=KEYS[5] then redis.call('SET',KEYS[5],ARGV[3],'EX',2592000) end
redis.call('INCRBY',KEYS[3],points)
redis.call('EXPIRE',KEYS[3],172800)
local newTotal=redis.call('INCRBY',KEYS[1],points)
redis.call('ZADD',KEYS[2],ARGV[3],ARGV[4]..':'..ARGV[5]..':'..points)
redis.call('ZADD',KEYS[7],ARGV[3],ARGV[4]..':'..ARGV[5]..':'..points)
if ARGV[7]~='' then redis.call('HSET',KEYS[14],ARGV[4]..':'..ARGV[5],ARGV[7]) end
redis.call('HINCRBY',KEYS[6],ARGV[5],1)
if ARGV[5]=='helpful' then redis.call('SET',KEYS[16],ARGV[3]) end
if ARGV[10]=='1' then
  if redis.call('SADD',KEYS[8],ARGV[8])==1 then redis.call('HINCRBY',KEYS[6],'projects',1) end
  if ARGV[11]=='1' and redis.call('SADD',KEYS[10],ARGV[8])==1 then redis.call('HINCRBY',KEYS[6],'launch',1) end
  redis.call('SADD',KEYS[9],ARGV[9])
  redis.call('SADD',KEYS[15],ARGV[8])
  redis.call('EXPIRE',KEYS[15],1209600)
  local streak=0
  local period=tonumber(ARGV[9])
  while streak<4 and redis.call('SISMEMBER',KEYS[9],tostring(period))==1 do
    streak=streak+1
    period=period-1
  end
  local previous=tonumber(redis.call('HGET',KEYS[6],'streak') or '0')
  if streak>previous then redis.call('HSET',KEYS[6],'streak',streak) end
end
for _, status in ipairs(cjson.decode(ARGV[12])) do
  if total<status.minimum and newTotal>=status.minimum then
    redis.call('ZADD',KEYS[7],ARGV[3],ARGV[4]..':status:'..status.name)
  end
end
if ARGV[5]=='design' and ARGV[13]=='1' then redis.call('HINCRBY',KEYS[6],'helpful-design',1) end
for _, achievement in ipairs(cjson.decode(ARGV[14])) do
  local count=tonumber(redis.call('HGET',KEYS[6],achievement.id) or '0')
  if count>=achievement.target and redis.call('HSETNX',KEYS[6],'unlocked:'..achievement.id,ARGV[3])==1 then
    redis.call('ZADD',KEYS[7],ARGV[3],ARGV[4]..':achievement:'..achievement.name)
  end
end
redis.call('ZINCRBY',KEYS[11],points,ARGV[6])
redis.call('ZINCRBY',KEYS[12],points,ARGV[6])
redis.call('ZADD',KEYS[13],newTotal,ARGV[6])
redis.call('EXPIRE',KEYS[11],1209600)
redis.call('EXPIRE',KEYS[12],5356800)
return {points,newTotal,bonus}
`;

export function periods(now) {
  const date = new Date(now).toISOString();
  return { day: date.slice(0, 10), week: communityWeek(now).index, month: date.slice(0, 7) };
}

const auditKey = id => `digivated:reputation:activity:${id}`;
export const helpfulMarkKey = commentId => `digivated:reputation:helpful:${commentId}`;
export const verifiedAwardKey = (accountId, projectId, reason) => `digivated:reputation:verified:${accountId}:${projectId}:${reason}`;

export async function awardReputation(redis, { accountId, projectId, commentId, reason, marker, duplicate, now, launch = false, helpfulDesign = false, verification = null, ownerBucket = '', networkBucket = '' }) {
  const { day, week, month } = periods(now);
  const source = `${projectId}:${commentId}`;
  return redis(['EVAL', AWARD, 19,
    pointsTotalKey(accountId), pointsLedgerKey(accountId), `digivated:points:day:${accountId}:${day}`,
    marker, duplicate || marker, statsKey(accountId), auditKey(accountId),
    `${statsKey(accountId)}:projects`, `${statsKey(accountId)}:weeks`, `${statsKey(accountId)}:launches`,
    boardKey(`week:${week}`), boardKey(`month:${month}`), boardKey('all'), `digivated:reputation:verification:${accountId}`, `${statsKey(accountId)}:week:${week}`, helpfulMarkKey(commentId),
    `digivated:reputation:maker-pair:${accountId}:${ownerBucket}:${day}`,
    `digivated:reputation:network:${networkBucket}:${day}`,
    `digivated:points:first:${accountId}`,
    REPUTATION_AWARDS[reason].points, DAILY_POINT_CAP, now, source, reason, accountId, verification ? JSON.stringify(verification) : '',
    projectId, week, ['meaningful', 'detailed'].includes(reason) ? '1' : '0', launch ? '1' : '0',
    JSON.stringify(COMMUNITY_STATUSES), helpfulDesign ? '1' : '0', JSON.stringify(REPUTATION_ACHIEVEMENTS), ownerBucket && networkBucket ? '1' : '0',
    CONTRIBUTOR_MINIMUM,
  ]);
}

function pairs(rows) {
  return Array.from({ length: (rows?.length || 0) / 2 }, (_, index) => rows.slice(index * 2, index * 2 + 2));
}

export async function readReputation(redis, id, now = Date.now()) {
  const { week } = periods(now);
  const [stats, label, audit, ledger, quest] = await Promise.all([
    redis(['HGETALL', statsKey(id)]), redis(['GET', labelKey(id)]),
    redis(['ZREVRANGE', auditKey(id), 0, 19, 'WITHSCORES']),
    redis(['ZREVRANGE', pointsLedgerKey(id), 0, 19, 'WITHSCORES']),
    redis(['SCARD', `${statsKey(id)}:week:${week}`]),
  ]);
  const fields = Array.isArray(stats) ? Object.fromEntries(pairs(stats)) : stats || {};
  const entries = new Map([...pairs(ledger), ...pairs(audit)]);
  const activity = [...entries].sort((a, b) => Number(b[1]) - Number(a[1])).slice(0, 20).map(([source, time]) => {
    const [, , kind, value] = source.split(':');
    if (kind === 'status' || kind === 'achievement') return { type: kind, label: value, date: Number(time) };
    return { label: REPUTATION_AWARDS[kind]?.label || 'Project feedback', points: Number(value || kind), date: Number(time) };
  });
  const achievements = REPUTATION_ACHIEVEMENTS.map(item => ({ id: item.id,
    count: Math.min(item.target, Number(fields[item.id]) || 0), unlocked: Boolean(fields[`unlocked:${item.id}`]) }));
  return { activity, achievements, label, projects: Number(fields.projects) || 0,
    challenge: { done: Math.min(3, Number(quest) || 0), goal: 3, reward: REPUTATION_AWARDS.challenge.points } };
}

export async function equipAchievement(redis, id, label) {
  if (label === '') {
    await redis(['DEL', labelKey(id)]);
    return true;
  }
  if (!REPUTATION_ACHIEVEMENTS.some(item => item.id === label)) return false;
  if (!await redis(['HGET', statsKey(id), `unlocked:${label}`])) return false;
  await redis(['SET', labelKey(id), label]);
  return true;
}

export async function readPublicReputations(redis, accountIds) {
  const ids = [...new Set(accountIds.filter(Boolean))];
  if (!ids.length) return new Map();
  const values = await redis(['MGET', ...ids.flatMap(id => [pointsTotalKey(id), labelKey(id)])]);
  return new Map(ids.map((id, index) => [id, publicReputation(values[index * 2], values[index * 2 + 1])]));
}

export async function contributorBoard(redis, period, now) {
  const { week, month } = periods(now);
  const key = { weekly: `week:${week}`, monthly: `month:${month}`, all: 'all' }[period];
  const rows = pairs(await redis(['ZREVRANGE', boardKey(key), 0, 99, 'WITHSCORES']));
  if (!rows.length) return [];
  const ids = rows.map(([id]) => id);
  const [profiles, reputation] = await Promise.all([
    redis(['MGET', ...ids.map(id => `digivated:creator:profile:${id}`)]),
    readPublicReputations(redis, ids),
  ]);
  // Link straight to the profile's address when it has one (no /creator?id= redirect).
  const slugs = await loadCreatorSlugMap(redis).then(index => index.map).catch(() => null);
  return rows.flatMap(([id, points], index) => {
    let profile;
    try { profile = JSON.parse(profiles[index]); } catch { return []; }
    return isPublicProfile(profile)
      ? [{ name: profile.name.slice(0, 60), href: slugs?.has(id) ? creatorPath({ id, name: profile.name }, slugs) : `/creator?id=${id}`, points: Number(points), ...reputation.get(id) }]
      : [];
  }).slice(0, 20);
}

export async function removeReputation(redis, id, now = Date.now()) {
  const { week, month } = periods(now);
  const stats = statsKey(id);
  await Promise.all([
    redis(['DEL', stats, `${stats}:projects`, `${stats}:weeks`, `${stats}:launches`, labelKey(id), auditKey(id),
      `digivated:reputation:verification:${id}`]),
    ...['all', `week:${week}`, `month:${month}`].map(period => redis(['ZREM', boardKey(period), id])),
  ]);
}
