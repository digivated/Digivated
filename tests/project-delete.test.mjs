import { test } from 'node:test';
import assert from 'node:assert/strict';
import { accountIndex, makeProjectAccountHandler } from '../server/project-account.mjs';

const secret = 'test-only';
const A = '11111111-1111-4111-8111-111111111111';
// mailboxVerified:false keeps ownedSubmissions to the plain index read (no legacy scan).
const account = { id: A, email: 'maker@example.com', mailboxVerified: false };
const env = { COMMUNITY_SUPABASE_URL: 'https://fixture.supabase.co', COMMUNITY_SUPABASE_PUBLISHABLE_KEY: 'sb_publishable_fixture', SUBMISSIONS_REDIS_REST_TOKEN: secret };
const row = { id: 'focus-1', accountId: A, email: account.email, name: 'Focus City', status: 'pending', revision: 2 };

function fakeRedis(record = row) {
  const calls = [];
  const redis = async command => {
    calls.push(command);
    if (command[0] === 'ZREVRANGE') return command[1] === accountIndex(account.email, secret) ? [record.id] : [];
    if (command[0] === 'MGET') return [JSON.stringify(record)];
    if (command[0] === 'EVAL') return 1;
    return null;
  };
  return { redis, calls };
}
function request(body, { origin = 'https://digivated.com', type = 'application/json' } = {}) {
  return { method: 'POST', url: '/api/project-account?action=delete-project', headers: { origin, 'content-type': type, authorization: 'Bearer fixture-token-000000000000' }, body };
}
function response() {
  return { statusCode: 0, headers: {}, body: '', setHeader(k, v) { this.headers[k] = v; }, end(text) { this.body = text; } };
}

test('delete-project refuses cross-site requests, wrong names, other people’s projects and signed-out callers', async () => {
  const { redis, calls } = fakeRedis();
  const handler = makeProjectAccountHandler({ env, redis, verifyAccount: async () => account });
  for (const [req, status] of [
    [request({ id: 'focus-1', confirm: 'Focus City' }, { origin: 'https://evil.example' }), 403],
    [request({ id: 'focus-1', confirm: 'Focus City' }, { type: 'text/plain' }), 403],
    [request({ id: 'focus-1' }), 400],
    [request({ id: 'focus-1', confirm: 'Focus' }), 400],
    [request({ id: '../x', confirm: 'Focus City' }), 400],
    [request({ id: 'someone-else', confirm: 'Focus City' }), 404],
  ]) {
    const res = response(); await handler(req, res);
    assert.equal(res.statusCode, status, JSON.stringify(req.body));
  }
  const signedOut = makeProjectAccountHandler({ env, redis, verifyAccount: async () => null });
  const res = response(); await signedOut(request({ id: 'focus-1', confirm: 'Focus City' }), res);
  assert.equal(res.statusCode, 401);
  assert.equal(calls.filter(c => c[0] === 'EVAL').length, 0, 'nothing changes unless every check passes');
});

test('delete-project archives the record and removes it from the site and the account list', async () => {
  const { redis, calls } = fakeRedis();
  const handler = makeProjectAccountHandler({ env, redis, verifyAccount: async () => account });
  const res = response(); await handler(request({ id: 'focus-1', confirm: '  focus   city ' }), res);
  assert.equal(res.statusCode, 200);
  assert.deepEqual(JSON.parse(res.body), { deleted: true, id: 'focus-1' });
  const evals = calls.filter(c => c[0] === 'EVAL');
  assert.equal(evals.length, 1);
  const [, , count, ...rest] = evals[0];
  assert.equal(count, 5);
  assert.deepEqual(rest.slice(0, 5), ['digivated:submission:focus-1', 'digivated:public:submission:focus-1', 'digivated:public:submissions', 'digivated:launch:free', accountIndex(account.email, secret)]);
  assert.equal(rest[5], 2, 'checks the revision it read');
  const saved = JSON.parse(rest[6]);
  assert.equal(saved.status, 'archived');
  assert.equal(saved.pagePublished, false);
  assert.equal(saved.revision, 3);
  assert.ok(saved.ownerDeletedAt);
  assert.equal(saved.name, 'Focus City', 'the record is kept, not wiped');
});

test('delete-project reports a concurrent change instead of overwriting it', async () => {
  const { redis } = fakeRedis();
  const racing = async command => command[0] === 'EVAL' ? -1 : redis(command);
  const handler = makeProjectAccountHandler({ env, redis: racing, verifyAccount: async () => account });
  const res = response(); await handler(request({ id: 'focus-1', confirm: 'Focus City' }), res);
  assert.equal(res.statusCode, 409);
});
