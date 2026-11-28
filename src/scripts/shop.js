// Plans page: turn the Starter and Pro buttons into Stripe Checkout, or say when a plan is paused.
import { startStripeCheckout, CheckoutError } from './stripe-checkout.js';

const buttons = [...document.querySelectorAll('[data-checkout-plan]')];
const money = cents => new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', trailingZeroDisplay: 'stripIfInteger' }).format(cents / 100);

const note = button => button.closest('.shop-card')?.querySelector('.shop-note');
const say = (button, text) => { const el = note(button); if (el) { el.textContent = text; el.hidden = !text; } };

if (buttons.length) {
  for (const button of buttons) {
    button.disabled = true;
    button.addEventListener('click', async () => {
      if (button.disabled) return;
      const label = button.querySelector('[data-shop-label]') || button;
      const original = label.textContent;
      button.disabled = true;
      label.textContent = 'Opening secure checkout…';
      say(button, '');
      try {
        window.digivatedTrack?.('checkout_started');
        location.assign(await startStripeCheckout(button.dataset.checkoutPlan));
      } catch (error) {
        label.textContent = original;
        button.disabled = false;
        if (error instanceof CheckoutError && error.code === 'signin') {
          location.assign('/login?next=' + encodeURIComponent('/membership'));
          return;
        }
        say(button, error instanceof CheckoutError ? error.message : 'Checkout is temporarily unavailable. Please try again shortly.');
      }
    });
  }
  (async () => {
    let plans = null;
    try {
      const response = await fetch('/api/submissions?action=launch-options', { cache: 'no-store', signal: AbortSignal.timeout(8000) });
      if (response.ok) plans = (await response.json()).plans || null;
    } catch { /* The buttons stay paused if availability can't be checked. */ }
    for (const button of buttons) {
      const offer = plans?.[button.dataset.checkoutPlan];
      const card = button.closest('.shop-card');
      if (offer?.price) {
        const price = card?.querySelector('[data-shop-price]');
        if (price) price.textContent = money(offer.price);
        button.disabled = false;
      } else {
        card?.classList.add('is-paused');
        const label = button.querySelector('[data-shop-label]') || button;
        label.textContent = 'Unavailable right now';
        say(button, 'Checkout is paused for a moment. Your free project is still available.');
      }
    }
  })();
}
