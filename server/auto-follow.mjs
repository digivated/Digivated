import { createClient } from '@supabase/supabase-js';
import { memberConfig } from './member-community.mjs';

// Every account follows the Digivated profile, once. The "done" set remembers who has been
// handled, so anyone who later unfollows stays unfollowed. No follow notifications are sent,
// so the Digivated inbox isn't flooded. Uses the same keys as the regular Follow button.
export const DIGIVATED_ACCOUNT_ID = 'f93275da-b86c-4bba-8d98-846c2e780f3a';
export const AUTO_FOLLOW_DONE = 'digivated:auto-follow:done';
const UUID = /^[a-f0-9]{8}-[a-f0-9]{4}-[1-8][a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/i;

// Adds the follow only the first time this account is seen. Returns true when it followed.
const ONCE = `if redis.call('SADD',KEYS[1],ARGV[1])==0 then return 0 end
if redis.call('EXISTS',KEYS[4])==0 then redis.call('SREM',KEYS[1],ARGV[1]);return 0 end
redis.call('SADD',KEYS[2],ARGV[1]);redis.call('SADD',KEYS[3],ARGV[2]);return 1`;

export async function autoFollowDigivated(redis, accountId) {
  const id = String(accountId || '');
  if (!UUID.test(id) || id === DIGIVATED_ACCOUNT_ID) return false;
  const result = await redis(['EVAL', ONCE, 4,
    AUTO_FOLLOW_DONE,
    `digivated:creator:followers:${DIGIVATED_ACCOUNT_ID}`,
    `digivated:creator:following:${id}`,
    `digivated:creator:profile:${DIGIVATED_ACCOUNT_ID}`,
    id, DIGIVATED_ACCOUNT_ID]);
  return Number(result) === 1;
}

// Never lets a problem here affect the request that called it.
export async function quietAutoFollow(redis, accountId) {
  try { return await autoFollowDigivated(redis, accountId); } catch { return false; }
}

// Catches up every existing account (and anyone the request hook missed). Cheap after the
// first run: only ids missing from the done set are touched.
export async function syncAutoFollows(env, redis, injected) {
  let client = injected;
  if (!client) {
    const cfg = memberConfig(env);
    if (!cfg || !env.COMMUNITY_SUPABASE_SECRET_KEY) return { followed: 0, skipped: true };
    client = createClient(cfg.url, env.COMMUNITY_SUPABASE_SECRET_KEY, { auth: { autoRefreshToken: false, persistSession: false, detectSessionInUrl: false } });
  }
  let followed = 0;
  for (let page = 1; page <= 200; page++) {
    const { data, error } = await client.auth.admin.listUsers({ page, perPage: 500 });
    if (error || !Array.isArray(data?.users)) break;
    const ids = data.users.filter(user => user && !user.is_anonymous && UUID.test(user.id || '')).map(user => user.id);
    if (ids.length) {
      const seen = await redis(['SMISMEMBER', AUTO_FOLLOW_DONE, ...ids]);
      for (let i = 0; i < ids.length; i++) if (Number(seen?.[i]) !== 1 && await autoFollowDigivated(redis, ids[i])) followed++;
    }
    if (data.users.length < 500) break;
  }
  return { followed };
}
