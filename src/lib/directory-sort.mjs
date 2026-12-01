import { reputationDiscoveryScore } from './reputation.mjs';

// All-time directory: filtering, ordering and section dividers. Pure functions,
// shared by the /discover page script and its tests.
export const DIRECTORY_SORTS = [
  ['top', 'Top'],
  ['new', 'Newest'],
  ['discussed', 'Most discussed'],
  ['needs', 'Needs feedback'],
  ['rising', 'Rising'],
  ['az', 'A–Z'],
];
export const sortKeys = DIRECTORY_SORTS.map(([key]) => key);

const upvotes = p => Number(p?.votes?.all) || 0;
export const directoryBoost = p => p?.fresh ? 0 : Math.max(0, Number(p?.directoryBoost) || 0);
const directoryRank = p => reputationDiscoveryScore(upvotes(p), p?.fresh ? 0 : p?.reputationBoost) + directoryBoost(p);
const comments = p => Number(p?.comments) || 0;
const when = p => { const t = Date.parse(p?.publishedAt || p?.date || ''); return Number.isFinite(t) ? t : 0; };
const byName = (a, b) => String(a.name).localeCompare(String(b.name), 'en', { sensitivity: 'base' });

// Phrase groups share a meaning. "ai writing" should still find a copywriting tool.
const CONCEPTS = [
  ['ai writing', 'ai writer', 'copy writing', 'copy writer', 'copywriting', 'copywriter'],
];

function editDistance(a, b) {
  if (a === b) return 0;
  if (Math.abs(a.length - b.length) > 1) return 2;
  let i = 0, j = 0, edits = 0;
  while (i < a.length && j < b.length) {
    if (a[i] === b[j]) { i++; j++; continue; }
    if (++edits > 1) return 2;
    if (a.length > b.length) i++;
    else if (b.length > a.length) j++;
    else { i++; j++; }
  }
  if (i < a.length || j < b.length) edits++;
  return edits;
}

export function matchesQuery(project, query) {
  let q = String(query || '').toLowerCase().replace(/\s+/g, ' ').trim();
  if (!q) return true;
  const text = `${project.name} ${project.creator || ''} ${project.category || ''} ${project.description || ''}`.toLowerCase();
  for (const phrases of CONCEPTS) {
    if (!phrases.some(phrase => q.includes(phrase))) continue;
    if (!phrases.some(phrase => text.includes(phrase))) return false;
    for (const phrase of [...phrases].sort((a, b) => b.length - a.length)) q = q.split(phrase).join(' ');
  }
  const words = q.split(/\s+/).filter(Boolean);
  if (!words.length) return true;
  const tokens = text.split(/[^a-z0-9]+/).filter(word => word.length >= 5 && word.length <= 24);
  return words.every(word => {
    if (text.includes(word)) return true;
    if (word.length < 5 || word.length > 24) return false;
    return tokens.some(token => editDistance(word, token) <= 1);
  });
}

export function filterProjects(projects, { query = '', category = '', featured = false } = {}) {
  return projects.filter(p => (!featured || p.status === 'featured') && (!category || p.category === category) && matchesQuery(p, query));
}

export function sortProjects(projects, sort = 'top') {
  const list = projects.slice();
  const tie = (a, b) => when(b) - when(a) || byName(a, b);
  if (sort === 'new') return list.sort(tie);
  if (sort === 'discussed') return list.sort((a, b) => comments(b) - comments(a) || upvotes(b) - upvotes(a) || tie(a, b));
  // Projects with the fewest comments first, newest first among equals: where feedback helps most.
  if (sort === 'needs') return list.sort((a, b) => comments(a) - comments(b) || tie(a, b));
  if (sort === 'rising') return list.sort((a, b) => (Number(b.rising) || 0) - (Number(a.rising) || 0) || (Number(b.votes?.weekly) || 0) - (Number(a.votes?.weekly) || 0) || tie(a, b));
  if (sort === 'az') return list.sort(byName);
  return list.sort((a, b) => directoryRank(b) - directoryRank(a) || upvotes(b) - upvotes(a) || comments(b) - comments(a) || tie(a, b));
}

// Divider label for a row: month for Newest, first letter for A–Z, none otherwise.
export function sectionLabel(project, sort) {
  if (sort === 'new') { const t = when(project); return t ? new Date(t).toLocaleDateString('en-US', { month: 'short', year: 'numeric', timeZone: 'UTC' }) : 'Earlier'; }
  if (sort === 'az') { const first = String(project.name || '').trim().charAt(0).toUpperCase(); return /[A-Z]/.test(first) ? first : '#'; }
  return '';
}

export function categoryCounts(projects) {
  const counts = new Map();
  for (const p of projects) if (p.category) counts.set(p.category, (counts.get(p.category) || 0) + 1);
  return [...counts].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
}
