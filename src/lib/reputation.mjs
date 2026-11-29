export const COMMUNITY_STATUSES = [
  { name: 'Newcomer', minimum: 0, boost: 0, emblem: '○' },
  { name: 'Contributor', minimum: 100, boost: 5, emblem: '△' },
  { name: 'Trusted Contributor', minimum: 300, boost: 10, emblem: '◇' },
  { name: 'Community Expert', minimum: 750, boost: 15, emblem: '✦' },
  { name: 'Community Leader', minimum: 1500, boost: 20, emblem: '⬡' },
  { name: 'Digivated Elite', minimum: 3000, boost: 25, emblem: '✧' },
  { name: 'Digivated Legend', minimum: 5000, boost: 30, emblem: '♕' },
];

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
