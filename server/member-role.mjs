// Member role: 'maker' (launches projects) or 'browser' (explores, gives feedback and joins
// discussions). Stored on its own key so profile saves never touch it. Accounts that never
// chose count as makers, which matches how every account behaved before roles existed.
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
export const ROLES = ['maker', 'browser'];
export const roleKey = id => `digivated:creator:role:${id}`;
export async function readRoles(redis, ids) {
  const list = [...new Set((ids || []).filter(id => UUID.test(String(id || ''))))];
  const roles = new Map();
  if (!list.length) return roles;
  let values = [];
  try { values = await redis(['MGET', ...list.map(roleKey)]); } catch { values = []; }
  list.forEach((id, index) => roles.set(id, Array.isArray(values) && values[index] === 'browser' ? 'browser' : 'maker'));
  return roles;
}
