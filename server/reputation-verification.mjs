import { AdminError } from './admin-auth.mjs';
import { commentKey } from './card-interactions.mjs';
import { resolveSubject } from './discussions.mjs';
import { scoreReview } from '../src/lib/feedback-score.mjs';
import { awardReputation, periods, verifiedAwardKey } from './reputation-store.mjs';

const VERIFIED = new Set(['helpful', 'design', 'testing', 'bug', 'detailed', 'challenge', 'implemented']);
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export async function verifyContribution(redis, body, now = Date.now()) {
  const { reason, commentId } = body;
  const evidence = typeof body.evidence === 'string' ? body.evidence.trim() : '';
  if (!VERIFIED.has(reason) || !UUID.test(commentId || '') || evidence.length < 15 || evidence.length > 500) {
    throw new AdminError(400, 'Choose a contribution and enter verification evidence (15–500 characters).');
  }
  const raw = await redis(['GET', commentKey(commentId)]);
  const entry = raw && JSON.parse(raw);
  if (!entry || entry.status !== 'approved' || entry.type !== 'project' || !entry.visitReview || !UUID.test(entry.accountId || '')) {
    throw new AdminError(404, 'Choose an approved project visit review.');
  }
  const subject = await resolveSubject(redis, 'project', entry.itemId);
  if (!subject?.ownerId || entry.maker || entry.accountId === subject.ownerId) {
    throw new AdminError(400, 'Verification requires a published project with a different verified owner.');
  }
  const score = scoreReview({ comment: entry.body });
  if (!score.useful || (reason === 'detailed' && !score.detailed)) {
    throw new AdminError(400, 'Verify a specific contribution with enough detail for its category.');
  }
  const { week } = periods(now);
  const marker = reason === 'challenge'
    ? `digivated:reputation:challenge:${entry.accountId}:${week}`
    : verifiedAwardKey(entry.accountId, entry.itemId, reason);
  const [awarded, total] = await awardReputation(redis, { accountId: entry.accountId, projectId: entry.itemId,
    commentId, reason, marker, now, helpfulDesign: reason === 'design' && body.helpfulDesign === true,
    verification: { evidence, verifiedBy: 'owner', verifiedAt: new Date(now).toISOString() },
  });
  if (Number(awarded) === -1) throw new AdminError(409, 'This contributor reached today’s earning limit. Verify again tomorrow.');
  if (Number(awarded) === -2) throw new AdminError(409, 'The weekly challenge requires qualifying feedback on three unique projects this week.');
  if (!Number(awarded)) throw new AdminError(409, 'This award has already been recorded.');
  return { awarded: Number(awarded), total: Number(total) };
}
