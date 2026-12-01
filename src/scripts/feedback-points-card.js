import { accountSession } from './account-session.js';
import { emptyState } from './empty-state.js';
import { COMMUNITY_STATUSES, communityProgress } from '../lib/reputation.mjs';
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
  const activityEmpty = find('[data-reputation-activity-empty]');
  const boardEmpty = find('[data-reputation-board-empty]');
  const tierPicker = find('.reputation-tier-picker');
  const tierOptions = [...page.querySelectorAll('[data-tier-option]')];
  const tierPreviews = [...page.querySelectorAll('[data-tier-preview]')];
  const milestones = [...page.querySelectorAll('[data-reputation-milestone]')];
  const tierAnnouncement = find('[data-tier-announcement]');
  let selectedManually = false;

  function selectTier(index, announce = false) {
    tierPicker?.style.setProperty('--selected-tier', String(index));
    tierPreviews.forEach((preview, position) => { preview.hidden = position !== index; });
    tierOptions.forEach((option, position) => { option.setAttribute('aria-pressed', String(position === index)); });
    if (announce) tierAnnouncement.textContent = tierPreviews[index].textContent.trim().replace(/\s+/g, ' ');
  }

  tierOptions.forEach((option, index) => {
    option.addEventListener('click', () => {
      selectedManually = true;
      selectTier(index, true);
    });
  });

  const badgeMarks = new Map([
    ...milestones.map(row => [row.dataset.reputationMilestone, row.querySelector('.reputation-mark')]),
    ...achievements.map(card => [card.querySelector('h3').textContent, card.querySelector('.reputation-mark')]),
    ...[...page.querySelectorAll('[data-reputation-award]')].map(row => [row.dataset.reputationAward, row.querySelector('.reputation-mark')]),
  ]);

  function feedIcon(name, fallback = 'Meaningful feedback') {
    const icon = document.createElement('span');
    icon.className = 'reputation-icon';
    const mark = badgeMarks.get(name) || badgeMarks.get(fallback);
    if (mark) icon.append(mark.cloneNode(true));
    return icon;
  }

  function feedDetail(title, detail) {
    const text = document.createElement('div');
    const description = document.createElement('small');
    description.textContent = detail;
    text.append(title, description);
    return text;
  }

  function feedAmount(value) {
    const amount = document.createElement('span');
    amount.className = 'reputation-feed-amount';
    amount.textContent = value;
    return amount;
  }

  function renderAchievements(data = {}) {
    for (const card of achievements) {
      const entry = data.achievements?.find(item => item.id === card.dataset.achievement);
      const button = card.querySelector('button');
      button.hidden = !entry?.unlocked;
      const equipped = data.label === card.dataset.achievement;
      button.textContent = equipped ? 'Remove label' : 'Equip label';
      button.setAttribute('aria-pressed', String(equipped));
      const target = Number(card.dataset.target);
      const count = Math.max(0, Math.min(target, Number(entry?.count) || 0));
      card.toggleAttribute('data-achievement-unlocked', Boolean(entry?.unlocked));
      card.querySelector('[data-achievement-lock]').hidden = Boolean(entry?.unlocked);
      card.style.setProperty('--achievement-progress', String(count / target));
      card.querySelector('[data-achievement-progress]').textContent = equipped ? 'Equipped' : entry?.unlocked ? 'Unlocked'
        : entry ? `${format.format(count)} / ${format.format(target)}` : 'Locked';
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
    boardEmpty.hidden = false;
    boardState.textContent = 'Loading contributors…';
    board.replaceChildren();
    try {
      const response = await fetch(`/api/feedback-points?action=leaders&period=${encodeURIComponent(period.value)}`, { signal: AbortSignal.timeout(10000) });
      if (!response.ok) throw Error();
      const { items } = await response.json();
      if (request !== boardRequest) return;
      boardState.textContent = items.length ? '' : 'No public contributors have earned points in this period yet.';
      boardEmpty.hidden = items.length > 0;
      board.replaceChildren(...items.map((item, index) => {
        const row = document.createElement('li');
        const link = document.createElement('a');
        link.textContent = item.name;
        link.href = item.href;
        const rank = document.createElement('span');
        rank.className = 'reputation-feed-rank';
        rank.textContent = String(index + 1);
        rank.setAttribute('aria-label', `Rank ${index + 1}`);
        const identity = feedDetail(link, `${item.status}${item.label ? ` · ${item.label}` : ''}`);
        identity.prepend(rank);
        row.append(feedIcon(item.status, 'Newcomer'), identity, feedAmount(`${format.format(item.points)} FP`));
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
    find('[data-points-boost]').replaceChildren(feedIcon(current.name), current.name);
    find('[data-points-progress-label]').textContent = next
      ? `${format.format(next.minimum - total)} FP to ${next.name}`
      : 'Highest community status reached';
    track.setAttribute('aria-label', 'Progress to your next community status');
    track.setAttribute('aria-valuenow', String(Math.round(progress * 100)));
    fill.style.setProperty('--points-progress', String(progress));
    if (!selectedManually) selectTier(COMMUNITY_STATUSES.indexOf(current));
    milestones.forEach(milestone => {
      const active = milestone.dataset.reputationMilestone === current.name;
      milestone.toggleAttribute('data-tier-current', active);
      if (active) milestone.setAttribute('aria-current', 'step');
      else milestone.removeAttribute('aria-current');
    });
    activityEmpty.hidden = rows.length > 0;
    activityState.textContent = 'Your earned points will appear here.';
    activity.replaceChildren(...rows.map(row => {
      const item = document.createElement('li');
      const title = document.createElement('strong');
      title.textContent = row.label;
      const label = row.type === 'status' ? 'Status reached'
        : row.type === 'achievement' ? 'Achievement unlocked'
        : Number.isFinite(row.points) ? `+${format.format(row.points)} FP` : '';
      item.append(feedIcon(row.label), feedDetail(title, dates.format(row.date)), feedAmount(label));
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
        activityEmpty.hidden = false;
        if (!selectedManually) selectTier(0);
        milestones.forEach(milestone => {
          milestone.removeAttribute('data-tier-current');
          milestone.removeAttribute('aria-current');
        });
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
      if (!balanceData) {
        status.replaceChildren(document.createTextNode('Points are temporarily unavailable. '));
        const retry = document.createElement('button');
        retry.type = 'button';
        retry.className = 'button';
        retry.textContent = 'Try again';
        retry.addEventListener('click', () => location.reload());
        status.append(retry);
        const slot = find('[data-points-empty]');
        if (slot) {
          slot.hidden = false;
          slot.replaceChildren(emptyState({ kind: 'error', title: 'Points are temporarily unavailable', description: 'Your points are still safe. Try loading them again.', actions: [{ label: 'Try again', className: 'button', onClick: () => location.reload() }] }));
        }
      }
      return;
    }
    balanceData = event.detail;
    const progress = boostProgress(week);
    find('[data-points-total]').textContent = format.format(total);
    find('[data-points-recent]').textContent = format.format(week);
    const slot = find('[data-points-empty]');
    if (slot) {
      slot.hidden = total !== 0;
      if (total === 0) slot.replaceChildren(emptyState({ kind: 'points', title: 'No points yet', description: 'Visit a project, try it, and leave specific feedback to earn your first point.', actions: [{ label: 'Find a project to review', href: '/discover?sort=needs', className: 'button' }] }));
    }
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
