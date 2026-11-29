import { accountSession } from './account-session.js';
import { communityProgress } from '../lib/reputation.mjs';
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
  const reputation = page.dataset.reputation === 'enabled';
  const activity = find('[data-reputation-activity]');
  const activityState = find('[data-reputation-activity-state]');
  let balanceData;
  let counterFrame;
  const dates = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium' });

  const achievements = [...page.querySelectorAll('[data-achievement]')];
  const achievementResult = find('[data-achievement-result]');
  const board = find('[data-reputation-board]');
  const period = find('[data-reputation-period]');
  const boardState = find('[data-reputation-board-state]');
  let boardRequest = 0;

  function renderAchievements(data = {}) {
    for (const card of achievements) {
      const entry = data.achievements?.find(item => item.id === card.dataset.achievement);
      const button = card.querySelector('button');
      button.hidden = !entry?.unlocked;
      const equipped = data.label === card.dataset.achievement;
      button.textContent = equipped ? 'Remove label' : 'Equip label';
      button.setAttribute('aria-pressed', String(equipped));
      card.querySelector('[data-achievement-progress]').textContent = entry?.unlocked ? 'Unlocked'
        : entry ? `${format.format(entry.count)} completed` : 'Locked';
    }
  }

  for (const card of achievements) {
    const button = card.querySelector('button');
    button.addEventListener('click', async () => {
      if (!balanceData) return;
      const label = balanceData.label === card.dataset.achievement ? '' : card.dataset.achievement;
      for (const item of achievements) item.querySelector('button').disabled = true;
      try {
        const result = await accountSession({ optional: true });
        if (result.state !== 'signed-in') throw Error('Sign in to equip a label.');
        const response = await fetch('/api/feedback-points', {
          method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${result.session.access_token}` },
          body: JSON.stringify({ action: 'equip-achievement', label }), signal: AbortSignal.timeout(10000),
        });
        if (!response.ok || !balanceData) throw Error('Your label could not be updated.');
        balanceData.label = label;
        renderAchievements(balanceData);
        achievementResult.textContent = label ? 'Achievement label equipped.' : 'Achievement label removed.';
      } catch (error) {
        achievementResult.textContent = error.message;
      } finally {
        for (const item of achievements) item.querySelector('button').disabled = false;
      }
    });
  }

  async function loadBoard() {
    const request = ++boardRequest;
    boardState.textContent = 'Loading contributors…';
    board.replaceChildren();
    try {
      const response = await fetch(`/api/feedback-points?action=leaders&period=${encodeURIComponent(period.value)}`, { signal: AbortSignal.timeout(10000) });
      if (!response.ok) throw Error();
      const { items } = await response.json();
      if (request !== boardRequest) return;
      boardState.textContent = items.length ? '' : 'No public contributors have earned points in this period yet.';
      board.replaceChildren(...items.map(item => {
        const row = document.createElement('li');
        const link = document.createElement('a');
        link.textContent = item.name;
        link.href = item.href;
        row.append(link, ` · ${item.emblem} ${item.status}${item.label ? ` · ${item.label}` : ''} · ${format.format(item.points)} FP`);
        return row;
      }));
    } catch {
      if (request === boardRequest) boardState.textContent = 'The contributor leaderboard is temporarily unavailable.';
    }
  }
  if (period) {
    period.addEventListener('change', loadBoard);
    loadBoard();
  }

  function renderReputation(total, rows) {
    const { current, next, progress } = communityProgress(total);
    find('[data-points-boost]').textContent = `${current.emblem} ${current.name}`;
    find('[data-points-progress-label]').textContent = next
      ? `${format.format(next.minimum - total)} FP to ${next.name}`
      : 'Highest community status reached';
    track.setAttribute('aria-label', 'Progress to your next community status');
    track.setAttribute('aria-valuenow', String(Math.round(progress * 100)));
    fill.style.setProperty('--points-progress', String(progress));
    activityState.hidden = rows.length > 0;
    activityState.textContent = 'Your earned points will appear here.';
    activity.replaceChildren(...rows.map(row => {
      const item = document.createElement('li');
      const description = row.type === 'status' ? `Status reached · ${row.label}`
        : row.type === 'achievement' ? `Achievement unlocked · ${row.label}`
        : `${row.label} · +${format.format(row.points)} FP`;
      item.textContent = `${dates.format(row.date)} · ${description}`;
      return item;
    }));
    cancelAnimationFrame(counterFrame);
    if (reduce.matches) return;
    const start = performance.now();
    const counter = find('[data-points-total]');
    const advance = now => {
      const portion = Math.min(1, (now - start) / 350);
      counter.textContent = format.format(Math.round(total * portion));
      if (portion < 1) counterFrame = requestAnimationFrame(advance);
    };
    counterFrame = requestAnimationFrame(advance);
  }

  function paint() {
    const signedIn = header.dataset.account === 'signed-in';
    balance.hidden = !signedIn;
    signIn.hidden = signedIn;
    if (!signedIn) {
      balanceData = undefined;
      cancelAnimationFrame(counterFrame);
      if (activity) {
        renderAchievements();
        achievementResult.textContent = '';
        activity.replaceChildren();
        activityState.hidden = false;
        activityState.textContent = 'Sign in to see your recent Feedback Points.';
      }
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
    if (reputation) {
      find('[data-reputation-projects]').textContent = format.format(event.detail.projects || 0);
      renderAchievements(event.detail);
      renderReputation(total, event.detail.activity || []);
      paint();
      return;
    }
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

  if (button) button.hidden = false;
  button?.addEventListener('click', () => {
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
