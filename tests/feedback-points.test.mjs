import test from 'node:test';
import assert from 'node:assert/strict';
import { makeFeedbackPointsHandler, visitToken, visitSeconds, withProjectBoosts } from '../server/feedback-points.mjs';
import { makeDiscussionHandler } from '../server/discussions.mjs';
import { verifyContribution } from '../server/reputation-verification.mjs';
import { listNotifications } from '../server/notifications.mjs';
import { scoreReview, boostVotes, firstFeedbackBonus } from '../src/lib/feedback-score.mjs';
import { caller, people, project, seed, verifyAccount } from './helpers/discussion-fixture.mjs';

const real = { skip: !process.env.DIGIVATED_TEST_REDIS_PORT };
const useful = 'The onboarding explains the pricing clearly and the demo loads quickly on my phone';

test('a comment earns points only when it is specific and follows a real visit', () => {
  assert.equal(scoreReview({ comment: 'nice', seconds: 60 }).points, 0);
  assert.equal(scoreReview({ comment: 'cool cool cool cool cool cool cool cool cool', seconds: 60 }).useful, false);
  assert.equal(scoreReview({ comment: 'Visit https://spam.test for more great stuff today friends', seconds: 60 }).useful, false);
  assert.deepEqual(scoreReview({ comment: useful, seconds: 3 }), { useful: true, visited: false, detailed: false, points: 0 });
  assert.equal(scoreReview({ comment: useful, seconds: 40 }).points, 5);
  assert.equal(scoreReview({ comment: `${useful}. I would add a comparison table for plans, an export button, keyboard shortcuts and a clearer empty state too`, seconds: 40 }).points, 10);
  assert.equal(boostVotes(29), 2);
  assert.equal(firstFeedbackBonus(0, 5), 5);
  assert.equal(firstFeedbackBonus(0, 10), 0);
  assert.equal(firstFeedbackBonus(0, 0), 0);
  assert.equal(firstFeedbackBonus(2, 5), 3);
  assert.equal(firstFeedbackBonus(5, 10), 0);
  assert.equal(firstFeedbackBonus(95, 10), 0);
});

test('visit tokens are bound to project and visitor and measure time away', () => {
  const token = visitToken('secret', 'project-one', 'visitor', 1_000);
  assert.equal(visitSeconds('secret', token, 'project-one', 'visitor', 31_000), 30);
  assert.equal(visitSeconds('secret', token, 'project-two', 'visitor', 31_000), 0);
  assert.equal(visitSeconds('secret', token, 'project-one', 'other', 31_000), 0);
  assert.equal(visitSeconds('other', token, 'project-one', 'visitor', 31_000), 0);
  assert.equal(visitSeconds('secret', token, 'project-one', 'visitor', 1_000 + 7 * 3_600_000), 0);
  assert.equal(visitSeconds('secret', token + 'x', 'project-one', 'visitor', 31_000), 0);
});

test('real Redis: a post-visit comment lands in the discussion, notifies the maker and awards points once', real, async () => {
  const { testRedis } = await import('./helpers/redis.mjs');
  const redis = testRedis(7); await seed(redis);
  let clock = Date.parse('2026-11-17T12:00:00Z');
  const env = { SUBMISSIONS_ORIGIN: 'https://digivated.com' };
  const call = caller(makeFeedbackPointsHandler({ redis, env, verifyAccount, now: () => clock }));
  const discuss = caller(makeDiscussionHandler({ redis, env, verifyAccount, now: () => clock }));

  assert.equal((await call('POST', '/api/feedback-points', { action: 'visit', id: 'missing' })).status, 404);
  const { data: { token } } = await call('POST', '/api/feedback-points', { action: 'visit', id: 'project-one' });
  clock += 45_000;
  assert.equal((await call('POST', '/api/feedback-points', { action: 'review', id: 'project-one', token, comment: useful })).status, 401, 'commenting needs an account');

  const earned = await call('POST', '/api/feedback-points', { action: 'review', id: 'project-one', token, comment: useful, displayName: 'Sam' }, { as: 'sam' });
  assert.equal(earned.status, 201);
  assert.deepEqual([earned.data.points, earned.data.total, earned.data.bonus, earned.data.reason, earned.data.href], [10, 10, 5, 'awarded', `/projects/pocketlog#comment-${earned.data.commentId}`]);
  const thread = (await discuss('GET', '/api/discussions?type=project&id=project-one')).data.comments;
  assert.deepEqual(thread.map(c => [c.author.name, c.body]), [['Sam', useful]]);
  assert.deepEqual((await listNotifications(redis, people.maker.id)).items.map(n => [n.actor, n.verb, n.subject]), [['Sam', 'commented on', 'Pocketlog']]);

  const again = await call('POST', '/api/feedback-points', { action: 'review', id: 'project-one', token, comment: `${useful} again with more` }, { as: 'sam' });
  assert.deepEqual([again.data.points, again.data.reason], [0, 'already-rewarded']);
  const own = await call('POST', '/api/feedback-points', { action: 'review', id: 'project-one', token, comment: useful }, { as: 'maker' });
  assert.equal(own.data.reason, 'own-project');
  const quick = await call('POST', '/api/feedback-points', { action: 'review', id: 'project-one', token: 'bad', comment: useful, displayName: 'Dev' }, { as: 'dev' });
  assert.equal(quick.data.reason, 'short-visit');

  const me = await call('GET', '/api/feedback-points?action=me', undefined, { as: 'sam' });
  assert.deepEqual(me.data, { total: 10, week: 10 });

  // Points earned this week lift the commenter's own launch.
  await redis(['SET', 'digivated:submission:sam-project', JSON.stringify({ ...project, id: 'sam-project', accountId: people.sam.id })]);
  const items = [{ id: 'sam-project', publishedAt: new Date(clock).toISOString() }, { id: 'project-one' }];
  assert.deepEqual(await withProjectBoosts(redis, items, clock), [{ ...items[0], directoryBoost: 1 }, items[1]]);
  await redis(['ZADD', `digivated:points:ledger:${people.sam.id}`, clock, 'other-project:fixture:10']);
  assert.deepEqual(await withProjectBoosts(redis, items, clock), [{ ...items[0], directoryBoost: 2 }, items[1]]);
  assert.deepEqual(await withProjectBoosts(redis, items, clock, true), items);
  assert.deepEqual(await withProjectBoosts(redis, [{ id: 'sam-project' }], clock + 8 * 86_400_000), [{ id: 'sam-project' }]);

  await redis(['SET', 'digivated:submission:project-two', JSON.stringify({ ...project, id: 'project-two', name: 'Fieldnote', slug: 'fieldnote' })]);
  const secondVisit = await call('POST', '/api/feedback-points', { action: 'visit', id: 'project-two' });
  clock += 45_000;
  const second = await call('POST', '/api/feedback-points', { action: 'review', id: 'project-two', token: secondVisit.data.token, comment: useful }, { as: 'sam' });
  assert.equal(second.data.bonus, undefined);
  assert.deepEqual([second.data.points, second.data.total, second.data.reason], [5, 15, 'awarded']);
});

test('real Redis: reputation retains older balances and atomically deduplicates concurrent reviews', real, async () => {
  const { testRedis } = await import('./helpers/redis.mjs');
  const redis = testRedis(7);
  await seed(redis);
  await redis(['SET', `digivated:points:total:${people.sam.id}`, '5']);
  const clock = Date.parse('2026-11-19T12:00:00Z');
  let now = clock;
  const env = { SUBMISSIONS_ORIGIN: 'https://digivated.com', DIGIVATED_REPUTATION: '1' };
  const call = caller(makeFeedbackPointsHandler({ redis, env, verifyAccount, now: () => now }));
  const { data: { token } } = await call('POST', '/api/feedback-points', { action: 'visit', id: 'project-one' });
  now += 45_000;

  const review = { action: 'review', id: 'project-one', token, comment: useful, displayName: 'Sam' };
  const results = await Promise.all([
    call('POST', '/api/feedback-points', review, { as: 'sam' }),
    call('POST', '/api/feedback-points', review, { as: 'sam' }),
  ]);
  assert.deepEqual(results.map(result => result.status), [201, 201]);
  assert.deepEqual(results.map(result => result.data.points).sort((a, b) => a - b), [0, 10]);
  const me = await call('GET', '/api/feedback-points?action=me', undefined, { as: 'sam' });
  assert.equal(me.data.total, 15);
  assert.equal(me.data.week, 10);
  assert.equal(me.data.projects, 1);
  assert.equal(me.data.reputation.status, 'Contributor');
  assert.equal(me.data.achievements.length, 7);
  assert.ok(me.data.activity.some(row => row.points === 10 && row.label === 'Meaningful feedback'));
  assert.ok(me.data.activity.some(row => row.type === 'status' && row.label === 'Contributor'));
  const commentId = results.find(result => result.data.points === 10).data.commentId;
  const discuss = caller(makeDiscussionHandler({ redis, env, verifyAccount, now: () => now }));
  const action = { action: 'helpful', type: 'project', id: 'project-one', commentId };
  assert.equal((await discuss('POST', '/api/discussions', action, { as: 'sam' })).status, 403);
  assert.equal((await discuss('POST', '/api/discussions', action, { as: 'maker' })).status, 200);
  assert.equal((await discuss('POST', '/api/discussions', action, { as: 'maker' })).status, 409);
  assert.equal(results.find(result => result.data.points === 10).data.upgrade.status, 'Contributor');
  await redis(['HSET', `digivated:reputation:stats:${people.sam.id}`, 'bug', 9]);
  const proof = { reason: 'bug', commentId, evidence: 'Reproduced independently and confirmed by the maker.' };
  assert.deepEqual(await verifyContribution(redis, proof, now), { awarded: 25, total: 55 });
  await assert.rejects(verifyContribution(redis, proof, now), { status: 409 });
  const equip = await call('POST', '/api/feedback-points', { action: 'equip-achievement', label: 'implemented' }, { as: 'sam' });
  assert.equal(equip.status, 400);
  const unlocked = await call('POST', '/api/feedback-points', { action: 'equip-achievement', label: 'bug' }, { as: 'sam' });
  assert.equal(unlocked.status, 200);
  const afterAward = await call('GET', '/api/feedback-points?action=me', undefined, { as: 'sam' });
  assert.equal(afterAward.data.label, 'bug');
  assert.ok(afterAward.data.activity.some(row => row.type === 'achievement' && row.label === 'Bug Hunter'));
  await redis(['SET', `digivated:creator:profile:${people.sam.id}`, JSON.stringify({ name: 'Sam', public: true })]);
  const leaders = await call('GET', '/api/feedback-points?action=leaders&period=weekly');
  assert.equal(leaders.data.items[0].points, 50);
  assert.equal(leaders.data.items[0].name, 'Sam');
  assert.equal(leaders.data.items[0].label, 'Bug Hunter');
  for (const period of ['monthly', 'all']) {
    const board = await call('GET', `/api/feedback-points?action=leaders&period=${period}`);
    assert.equal(board.data.items[0].points, period === 'all' ? 55 : 50);
  }
  await redis(['SET', 'digivated:submission:sam-project', JSON.stringify({ ...project, id: 'sam-project', accountId: people.sam.id })]);
  const items = [{ id: 'sam-project', publishedAt: new Date(now).toISOString() }];
  assert.deepEqual(await withProjectBoosts(redis, items, now, false, true), [{ ...items[0], reputationBoost: 10 }]);
  assert.deepEqual(await withProjectBoosts(redis, items, now, true, true), items);
});
