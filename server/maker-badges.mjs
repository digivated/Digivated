import { launchBounds } from '../src/lib/launch-calendar.mjs';
import { makerBadges } from '../src/lib/maker-badges.mjs';
import { pointsLedgerKey } from './reputation-store.mjs';

// Last week's frozen podium. Live ranks are not shown, so a badge never
// appears for a place that has not been recorded.
export async function placedTopThree(redis, ids, now = Date.now()) {
  const week = new Date(launchBounds('previous', now).start).toISOString().slice(0, 10);
  const list = [...new Set(ids.filter(id => typeof id === 'string' && /^[a-z0-9][a-z0-9-]{0,99}$/.test(id)))].slice(0, 8);
  if (!list.length) return false;
  try {
    const rows = await Promise.all(list.map(id => redis(['ZRANGE', `digivated:podium:project:${id}`, 0, -1, 'WITHSCORES'])));
    return rows.some(row => {
      if (!Array.isArray(row)) return false;
      for (let i = 0; i < row.length; i += 2) {
        const rank = Number(row[i + 1]);
        if (rank >= 1 && rank <= 3 && String(row[i] || '').slice(0, 10) === week) return true;
      }
      return false;
    });
  } catch { return false; }
}

export async function earnedMakerBadges(redis, id, projects) {
  const launches = Array.isArray(projects) ? projects.length : 0;
  let feedbackGiven = 0;
  let weeklyTop3 = false;
  try { feedbackGiven = Number(await redis(['ZCARD', pointsLedgerKey(id)])) || 0; } catch { feedbackGiven = 0; }
  try { weeklyTop3 = await placedTopThree(redis, (projects || []).map(project => project.id)); } catch { weeklyTop3 = false; }
  return makerBadges({ launches, feedbackGiven, weeklyTop3 });
}
