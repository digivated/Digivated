// Earned marks only. Callers pass counts that already exist in Redis or the
// public project list. A missing count stays off the profile.
export function makerBadges({ launches = 0, feedbackGiven = 0, weeklyTop3 = false } = {}) {
  const badges = [];
  if (Number(launches) >= 1) badges.push({ id: 'first-launch', label: 'First launch' });
  if (Number(feedbackGiven) >= 10) badges.push({ id: 'feedback-10', label: '10 feedback given' });
  if (weeklyTop3 === true) badges.push({ id: 'top-week', label: 'Top 3 of the week' });
  return badges;
}
