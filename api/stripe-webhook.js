import { makeStripeWebhookHandler } from '../server/stripe-handlers.mjs';
// Stripe signs the exact request bytes, so Vercel must not parse the body.
export const config = { api: { bodyParser: false } };
export default makeStripeWebhookHandler();
