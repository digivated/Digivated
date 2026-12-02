import test from 'node:test';
import assert from 'node:assert/strict';
import { COMMUNITY_STATUSES, communityProgress, reputationDiscoveryScore } from '../src/lib/reputation.mjs';
import { sortProjects } from '../src/lib/directory-sort.mjs';

test('community statuses use lifetime thresholds without rounding up', () => {
  for (const [index, status] of COMMUNITY_STATUSES.entries()) {
    assert.equal(communityProgress(status.minimum).current, status);
    if (index) assert.equal(communityProgress(status.minimum - 1).current, COMMUNITY_STATUSES[index - 1]);
  }
  assert.equal(communityProgress(20).progress, 0.5);
  assert.equal(communityProgress(12).current.name, 'Contributor');
  assert.equal(Math.round(communityProgress(12).progress * 100), 10);
  assert.equal(communityProgress(500).next, null);
  assert.equal(communityProgress(6000).next, null);
});

test('discovery boost is bounded and based on organic support', () => {
  assert.equal(reputationDiscoveryScore(0, 30), 0);
  assert.equal(reputationDiscoveryScore(10, 30), 13);
  assert.equal(reputationDiscoveryScore(100, 30), 105);
  assert.equal(reputationDiscoveryScore(10, 100), 13);

  const boosted = { name: 'Boosted', votes: { all: 10 }, reputationBoost: 30 };
  const organic = { name: 'Organic', votes: { all: 12 } };
  assert.deepEqual(sortProjects([organic, boosted]), [boosted, organic]);
  const fresh = { ...boosted, fresh: true };
  assert.deepEqual(sortProjects([fresh, organic]), [organic, fresh]);
  assert.equal(boosted.votes.all, 10);
});
