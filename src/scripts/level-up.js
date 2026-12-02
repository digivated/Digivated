import { COMMUNITY_STATUSES } from '../lib/reputation.mjs';

const tones = ['#6d7c8f', '#2f8f86', '#3c7ea3', '#7a5eab', '#3e8a62', '#c47a45', '#e0b03a'];

function medalSvg(tier, index) {
  const color = tones[index] || tones[0];
  return `<svg class="reputation-medal" width="88" height="88" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="${color}"/><circle cx="12" cy="12" r="10" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width=".8"/><text x="12" y="13.2" text-anchor="middle" fill="#fffdf8" font-size="7.5" font-family="Inter, sans-serif">${tier.emblem}</text></svg>`;
}

export function showLevelUp(upgrade, { discovery = false } = {}) {
  if (!upgrade?.status) return;
  document.querySelector('.level-up')?.remove();
  const index = COMMUNITY_STATUSES.findIndex(item => item.name === upgrade.status);
  const tier = COMMUNITY_STATUSES[index] || { name: upgrade.status, emblem: upgrade.emblem || '○', boost: 0 };
  const dialog = document.createElement('dialog');
  dialog.className = 'level-up';
  dialog.setAttribute('aria-labelledby', 'level-up-title');
  const burst = document.createElement('span');
  burst.className = 'level-up-burst';
  burst.setAttribute('aria-hidden', 'true');
  const kicker = document.createElement('p');
  kicker.className = 'level-up-kicker';
  kicker.textContent = 'New status';
  const medal = document.createElement('span');
  medal.className = 'level-up-medal';
  medal.innerHTML = medalSvg(tier, Math.max(0, index));
  const title = document.createElement('h2');
  title.id = 'level-up-title';
  title.textContent = tier.name;
  const perks = document.createElement('ul');
  const lines = ['Your comments show this status.'];
  if (discovery && tier.boost) lines.push(`+${tier.boost}% discovery boost on your launches.`);
  for (const line of lines) {
    const item = document.createElement('li');
    item.textContent = line;
    perks.append(item);
  }
  const actions = document.createElement('div');
  actions.className = 'level-up-actions';
  const share = document.createElement('button');
  share.type = 'button';
  share.className = 'button';
  share.textContent = 'Share';
  const close = document.createElement('button');
  close.type = 'button';
  close.className = 'button primary';
  close.textContent = 'Continue';
  actions.append(share, close);
  dialog.append(burst, kicker, medal, title, perks, actions);
  const dismiss = () => { if (dialog.open) dialog.close(); dialog.remove(); };
  close.addEventListener('click', dismiss);
  dialog.addEventListener('cancel', event => { event.preventDefault(); dismiss(); });
  share.addEventListener('click', async () => {
    const text = `I reached ${tier.name} on Digivated.`;
    const url = 'https://digivated.com/points';
    if (navigator.share) {
      try { await navigator.share({ title: tier.name, text, url }); return; }
      catch (error) { if (error?.name === 'AbortError') return; }
    }
    try {
      await navigator.clipboard.writeText(`${text} ${url}`);
      share.textContent = 'Link copied';
    } catch {
      share.textContent = 'Copy the page link';
    }
  });
  document.body.append(dialog);
  if (typeof dialog.showModal === 'function') dialog.showModal();
  else dialog.setAttribute('open', '');
  close.focus();
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) medal.classList.add('is-arriving');
}
