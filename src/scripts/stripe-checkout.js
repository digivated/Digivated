import { accountSession } from './account-session.js';

// Asks the server for a hosted Stripe Checkout page for this plan and returns its URL.
// The server decides the price from its own settings; the browser only names the plan.
export class CheckoutError extends Error {
  constructor(message, code = 'failed') { super(message); this.code = code; }
}

export async function startStripeCheckout(plan) {
  let state;
  try { state = await accountSession(); }
  catch { throw new CheckoutError('Sign-in is temporarily unavailable. Please try again shortly.'); }
  if (state.state !== 'signed-in' || !state.session?.access_token) {
    throw new CheckoutError('Sign in to your Digivated account, then choose a plan.', 'signin');
  }
  let response;
  try {
    response = await fetch('/api/stripe-checkout', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${state.session.access_token}` },
      body: JSON.stringify({ plan }),
      signal: AbortSignal.timeout(25000),
    });
  } catch { throw new CheckoutError('Checkout is temporarily unavailable. Please try again shortly.'); }
  const data = await response.json().catch(() => ({}));
  if (!response.ok || typeof data.url !== 'string') throw new CheckoutError(data.error || 'Checkout is temporarily unavailable. Please try again shortly.', response.status === 409 ? 'owned' : 'failed');
  let target;
  try { target = new URL(data.url); } catch { throw new CheckoutError('Checkout is temporarily unavailable. Please try again shortly.'); }
  if (target.origin !== 'https://checkout.stripe.com') throw new CheckoutError('Checkout is temporarily unavailable. Please try again shortly.');
  return target.href;
}
