import { boostProgress } from '../lib/feedback-score.mjs';

const page = document.querySelector('[data-feedback-points]');
const header = document.querySelector('[data-site-header]');

if (page && header) {
  const find = selector => page.querySelector(selector);
  const balance = find('[data-points-balance]');
  const status = find('[data-points-status]');
  const metrics = find('[data-points-metrics]');
  const signIn = find('[data-points-signin]');
  const track = find('.points-track');
  const fill = find('[data-points-fill]');
  const format = new Intl.NumberFormat();
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let balanceData;

  function paint() {
    const signedIn = header.dataset.account === 'signed-in';
    balance.hidden = !signedIn;
    signIn.hidden = signedIn;
    if (!signedIn) {
      balanceData = undefined;
      return;
    }
    metrics.hidden = !balanceData;
    status.hidden = !!balanceData;
  }

  document.addEventListener('digivated:points', event => {
    const { total, week } = event.detail || {};
    if (!Number.isFinite(total) || !Number.isFinite(week)) {
      if (!balanceData) status.textContent = 'Points are temporarily unavailable. Try again shortly.';
      return;
    }
    balanceData = event.detail;
    const progress = boostProgress(week);
    find('[data-points-total]').textContent = format.format(total);
    find('[data-points-recent]').textContent = format.format(week);
    find('[data-points-boost]').textContent = '+' + format.format(progress.boosts);
    find('[data-points-progress-label]').textContent = `${progress.toNext} more ${progress.toNext === 1 ? 'point' : 'points'} to your next boost`;
    track.setAttribute('aria-valuenow', String(progress.into));
    fill.style.setProperty('--points-progress', String(progress.into / Number(track.getAttribute('aria-valuemax'))));
    paint();
  });
  new MutationObserver(paint).observe(header, { attributes: true, attributeFilter: ['data-account'] });
  paint();

  const list = find('[data-points-demo-list]');
  const project = find('[data-points-demo-boosted]');
  const score = find('[data-points-demo-score]');
  const button = find('[data-points-demo-button]');
  const exampleStatus = find('[data-points-demo-status]');
  let boosted = false;

  button.hidden = false;
  button.addEventListener('click', () => {
    const rows = [...list.children];
    for (const row of rows) row.getAnimations()?.forEach(animation => animation.cancel());
    const positions = new Map(rows.map(row => [row, row.getBoundingClientRect().top]));
    boosted = !boosted;
    if (boosted) list.prepend(project);
    else list.append(project);
    project.classList.toggle('is-boosted', boosted);
    score.textContent = boosted ? '10 upvotes + 2 boost' : '10 upvotes';
    button.textContent = boosted ? 'Reset example' : 'Show example boost';
    exampleStatus.textContent = boosted ? 'Project B moves to first place with a directory score of 12.' : 'Project A returns to first place.';
    if (reduce.matches) return;
    for (const row of rows) {
      const distance = positions.get(row) - row.getBoundingClientRect().top;
      row.animate([{ transform: `translateY(${distance}px)` }, { transform: 'translateY(0)' }], { duration: 360, easing: 'cubic-bezier(.2,.8,.2,1)' });
    }
  });
}
