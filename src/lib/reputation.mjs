export const COMMUNITY_STATUSES = [
  { name: 'Newcomer', minimum: 0, boost: 0, emblem: '○' },
  { name: 'Contributor', minimum: 10, boost: 5, emblem: '△' },
  { name: 'Trusted Contributor', minimum: 30, boost: 10, emblem: '◇' },
  { name: 'Community Expert', minimum: 75, boost: 15, emblem: '✦' },
  { name: 'Community Leader', minimum: 150, boost: 20, emblem: '⬡' },
  { name: 'Digivated Elite', minimum: 300, boost: 25, emblem: '✧' },
  { name: 'Digivated Legend', minimum: 500, boost: 30, emblem: '♕' },
];

const DAY_MS = 86_400_000;
const WEEK_MS = 7 * DAY_MS;

// Same week index the reputation ledger uses (Monday-aligned via the +3 day offset).
export function communityWeek(now = Date.now()) {
  const index = Math.floor((now + 3 * DAY_MS) / WEEK_MS);
  const start = index * WEEK_MS - 3 * DAY_MS;
  return { index, start, end: start + WEEK_MS };
}

export const REPUTATION_AWARDS = {
  meaningful: { label: 'Meaningful feedback', points: 10 },
  helpful: { label: 'Feedback marked helpful', points: 15 },
  design: { label: 'Actionable design suggestion', points: 15 },
  testing: { label: 'Project functionality testing', points: 20 },
  bug: { label: 'Verified bug report', points: 25 },
  detailed: { label: 'Detailed project review', points: 30 },
  challenge: { label: 'Weekly feedback challenge', points: 40 },
  implemented: { label: 'Successfully implemented suggestion', points: 50 },
};

export function communityProgress(points) {
  const nextIndex = COMMUNITY_STATUSES.findIndex(status => status.minimum > points);
  if (nextIndex < 0) return { current: COMMUNITY_STATUSES.at(-1), next: null, progress: 1 };
  const next = COMMUNITY_STATUSES[nextIndex];
  const current = COMMUNITY_STATUSES[Math.max(0, nextIndex - 1)];
  return { current, next, progress: Math.max(0, (points - current.minimum) / (next.minimum - current.minimum)) };
}

export function reputationDiscoveryScore(votes, percent) {
  const organic = Math.max(0, Number(votes) || 0);
  const boost = Math.min(30, Math.max(0, Number(percent) || 0));
  return organic + Math.min(5, organic * boost / 100);
}

export const REPUTATION_ACHIEVEMENTS = [
  { id: 'bug', name: 'Bug Hunter', target: 10, description: 'Submit 10 verified bug reports.' },
  { id: 'helpful-design', name: 'Design Eye', target: 25, description: 'Share 25 helpful design suggestions.' },
  { id: 'implemented', name: 'Impact Maker', target: 10, description: 'Have 10 suggestions implemented.' },
  { id: 'projects', name: 'Builder’s Ally', target: 50, description: 'Help 50 unique projects.' },
  { id: 'streak', name: 'Consistent Contributor', target: 4, description: 'Give feedback in four consecutive weeks.' },
  { id: 'helpful', name: 'Community Favorite', target: 100, description: 'Earn 100 helpful feedback votes.' },
  { id: 'launch', name: 'Launch Supporter', target: 25, description: 'Review 25 newly launched projects.' },
];

export function publicReputation(total, label) {
  const { current } = communityProgress(Number(total) || 0);
  return { status: current.name, emblem: current.emblem,
    label: REPUTATION_ACHIEVEMENTS.find(item => item.id === label)?.name || '' };
}
