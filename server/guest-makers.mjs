// Every launch has a maker profile, like Product Hunt. When the maker has no Digivated account, an
// automatic "guest" profile is made from the launch (their name only — never their email). People can
// follow it right away. When the real maker signs in with the email they launched with, they take it
// over: followers move to their account and the guest profile forwards to their real one.
import { createHmac, randomUUID } from 'node:crypto';

const UUID = /^[a-f0-9]{8}-[a-f0-9]{4}-[1-5][a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/i;
const profileKey = id => `digivated:creator:profile:${id}`;
export const guestLinkKey = submissionId => `digivated:submission:guest-maker:${submissionId}`;
const guestEmailKey = (email, secret) => `digivated:guest-maker:${createHmac('sha256', `guest-maker:${secret}`).update(String(email).trim().toLowerCase()).digest('hex')}`;
const cleanName = value => String(value || '').replace(/[\u0000-\u001f\u007f]/g, '').replace(/\s+/g, ' ').trim().slice(0, 60);

// The guest profile id for a launch, creating it (and the profile) on first use. Launches by the same
// email share one guest profile. Returns '' when the launch has no usable name or email.
export async function guestMakerFor(redis, record, secret) {
  if (!record?.id || record.accountId) return '';
  const existing = String(await redis(['GET', guestLinkKey(record.id)]) || '');
  if (UUID.test(existing)) return existing;
  const name = cleanName(record.creator);
  const email = String(record.email || '').trim().toLowerCase();
  if (name.length < 2 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return '';
  const emailKey = guestEmailKey(email, secret || 'test-only');
  await redis(['SET', emailKey, randomUUID(), 'NX']);
  const id = String(await redis(['GET', emailKey]) || '');
  if (!UUID.test(id)) return '';
  await redis(['SET', guestLinkKey(record.id), id, 'NX']);
  const now = new Date().toISOString();
  await redis(['SET', profileKey(id), JSON.stringify({ name, bio: '', website: '', social: '', public: true, guest: true, hasLogo: false, createdAt: record.publishedAt || record.date || now, updatedAt: now }), 'NX']);
  return String(await redis(['GET', guestLinkKey(record.id)]) || id);
}

// Move a guest profile's followers to the real account and forward the guest profile there.
export async function claimGuestMaker(redis, guestId, accountId) {
  if (!UUID.test(guestId || '') || !UUID.test(accountId || '') || guestId === accountId) return false;
  let profile;
  try { profile = JSON.parse(await redis(['GET', profileKey(guestId)]) || 'null'); } catch { return false; }
  if (!profile?.guest || profile.mergedInto) return false;
  const followers = await redis(['SMEMBERS', `digivated:creator:followers:${guestId}`]) || [];
  for (const follower of followers) {
    await redis(['SREM', `digivated:creator:following:${follower}`, guestId]);
    if (follower !== accountId) {
      await redis(['SADD', `digivated:creator:following:${follower}`, accountId]);
      await redis(['SADD', `digivated:creator:followers:${accountId}`, follower]);
    }
  }
  await redis(['DEL', `digivated:creator:followers:${guestId}`]);
  await redis(['SET', profileKey(guestId), JSON.stringify({ ...profile, mergedInto: accountId, updatedAt: new Date().toISOString() })]);
  // Members who never saved a profile start from the name they launched under.
  await redis(['SET', profileKey(accountId), JSON.stringify({ name: profile.name, bio: '', website: '', social: '', public: true, hasLogo: false, createdAt: profile.createdAt || new Date().toISOString(), updatedAt: new Date().toISOString() }), 'NX']);
  // The member shows on People right away; the forwarded guest profile no longer does.
  await redis(['ZREM', 'digivated:creator:public', guestId]).catch(() => null);
  await redis(['ZADD', 'digivated:creator:public', 'NX', Date.now(), accountId]).catch(() => null);
  return true;
}
