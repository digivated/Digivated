// Retired: Pro and Starter access is now an account plan bought through Stripe
// (see stripe-billing.mjs and plans.mjs). Only two small helpers remain here.
import { createHash, timingSafeEqual } from 'node:crypto';

export const FOUNDING_HREF = '/membership';
export function publishAuthorized(authorization, env = process.env) {
  const expected = typeof env.CAROUSEL_PUBLISH_SECRET === 'string' ? env.CAROUSEL_PUBLISH_SECRET : '';
  const provided = typeof authorization === 'string' && authorization.startsWith('Bearer ') ? authorization.slice('Bearer '.length) : '';
  const configured = /^[a-f0-9]{64}$/i.test(expected);
  const same = timingSafeEqual(createHash('sha256').update(expected).digest(), createHash('sha256').update(provided).digest());
  return configured && same;
}
