// One public offer. Pro is bought through Stripe Checkout (see server/stripe-billing.mjs).
export const membership = Object.freeze({
  name: 'Digivated Pro',
  priceUSD: 5,
  billing: 'one-time',
  // News is free for everyone and is not a membership benefit.
  newsAccess: 'free',
  // Unlimited project uploads that publish instantly (see src/lib/plans.mjs).
  projectLimit: 0,
});
