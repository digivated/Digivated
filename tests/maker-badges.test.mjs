import test from 'node:test';
import assert from 'node:assert/strict';
import { makerBadges } from '../src/lib/maker-badges.mjs';

test('maker badges only appear when the count is already earned', () => {
  assert.deepEqual(makerBadges({ launches: 0, feedbackGiven: 0, weeklyTop3: false }), []);
  assert.deepEqual(makerBadges({ launches: 1 }).map(badge => badge.label), ['First launch']);
  assert.deepEqual(makerBadges({ feedbackGiven: 9 }), []);
  assert.deepEqual(makerBadges({ feedbackGiven: 10 }).map(badge => badge.id), ['feedback-10']);
  assert.deepEqual(makerBadges({ weeklyTop3: true }).map(badge => badge.label), ['Top 3 of the week']);
  assert.equal(makerBadges({ launches: 2, feedbackGiven: 12, weeklyTop3: true }).length, 3);
});
