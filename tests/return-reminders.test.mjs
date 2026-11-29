import assert from 'node:assert/strict';
import { createHmac } from 'node:crypto';
import test from 'node:test';
import { makeReturnEmailHandler } from '../server/return-emails.mjs';
import { makeReturnReminderHandler, noteReminderActivity, readReminder } from '../server/return-reminders.mjs';
import { testRedis } from './helpers/redis.mjs';

const day = 86_400_000;
const real = { skip: !process.env.DIGIVATED_TEST_REDIS_PORT };
const account = { id: 'a5b2b29e-1aa2-4000-8000-63cfcc6be725', email: 'sample@example.com' };
const env = { SUBMISSIONS_REDIS_REST_TOKEN: 'test-secret', CRON_SECRET: 'test-cron', SIGNUP_RESEND_API_KEY: 'test-key',
  SIGNUP_EMAIL_FROM: 'Digivated <mail@example.com>', WEEKLY_EMAIL_POSTAL_ADDRESS: '1 Example Street' };
const invoke = async (handler, method, url, headers = {}) => {
  let body;
  const res = { setHeader() {}, end(value) { body = value.startsWith('{') ? JSON.parse(value) : value; } };
  await handler({ method, url, headers }, res);
  return { status: res.statusCode, body };
};
const prefsHeaders = { origin: 'https://digivated.com', 'content-type': 'application/json' };
const cronHeaders = { authorization: 'Bearer test-cron' };

test('real Redis: reminders require opt-in, reset on activity, and send once after two weeks', real, async () => {
  const redis = testRedis(15);
  await redis(['FLUSHDB']);
  const start = Date.UTC(2026, 10, 28);
  let now = start;
  const sends = [];
  const reminder = makeReturnReminderHandler({ env, redis, now: () => now, fetcher: async (_url, request) => {
    sends.push(JSON.parse(request.body));
    return { ok: true };
  } });
  const preferences = makeReturnEmailHandler({ env, redis, now: () => now, verifyAccount: async () => account });
  const run = () => invoke(reminder, 'GET', '/api/return-reminders', cronHeaders);
  assert.equal((await invoke(reminder, 'GET', '/api/return-reminders')).status, 401);
  await noteReminderActivity(redis, account, now);
  assert.equal(await readReminder(redis, account.id), null);
  assert.equal((await invoke(preferences, 'POST', '/api/return-emails?action=reminder-on', prefsHeaders)).body.subscribed, true);
  now = start + 13 * day;
  assert.equal((await run()).body.sent, 0);
  await noteReminderActivity(redis, account, now);
  now = start + 26 * day;
  assert.equal((await run()).body.sent, 0);
  now = start + 27 * day;
  await Promise.all([run(), run()]);
  assert.equal(sends.length, 1);
  assert.deepEqual(sends[0].to, [account.email]);
  assert.match(sends[0].text, /Unsubscribe from reminders:/);
  assert.equal(sends[0].headers['List-Unsubscribe-Post'], 'List-Unsubscribe=One-Click');
  assert.equal(await readReminder(redis, account.id), null);
  assert.equal((await run()).body.sent, 0);
});

test('real Redis: changing addresses and confirmed unsubscribe cancel pending reminders', real, async () => {
  const redis = testRedis(15);
  await redis(['FLUSHDB']);
  const preferences = makeReturnEmailHandler({ env, redis, verifyAccount: async () => account });
  const optIn = () => invoke(preferences, 'POST', '/api/return-emails?action=reminder-on', prefsHeaders);
  await optIn();
  await noteReminderActivity(redis, { ...account, email: 'new@example.com' });
  assert.equal(await readReminder(redis, account.id), null);
  await optIn();
  const { consent } = JSON.parse(await readReminder(redis, account.id));
  const signature = createHmac('sha256', env.SUBMISSIONS_REDIS_REST_TOKEN).update(`return-reminder:${account.id}:${consent}`).digest('hex');
  const url = `/api/return-emails?action=reminder-unsubscribe&id=${account.id}&consent=${consent}&signature=${signature}`;
  assert.equal((await invoke(preferences, 'GET', url)).status, 200);
  assert.ok(await readReminder(redis, account.id), 'scanning the link must not unsubscribe');
  assert.equal((await invoke(preferences, 'POST', url)).status, 200);
  assert.equal(await readReminder(redis, account.id), null);
  await optIn();
  await invoke(preferences, 'POST', url);
  assert.ok(await readReminder(redis, account.id), 'an older email cannot cancel newer consent');
});
