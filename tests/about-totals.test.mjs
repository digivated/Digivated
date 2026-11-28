import test from 'node:test';
import assert from 'node:assert/strict';
import { makePublicHandler } from '../server/public-community.mjs';

const record = (id, creator, publishedAt, status = 'approved') => ({
  id, creator, status, publishedAt, date: publishedAt, name: id,
  consent: true, image: 'fixture-image', url: 'https://example.test/' + id,
  description: 'A project for the about totals fixture.', category: 'Apps',
});

async function totals(now) {
  const records = new Map([
    ['old', record('old', 'Indie  Maker', '2026-11-25T14:00:00Z')],
    ['fresh', record('fresh', 'indie maker', '2026-11-30T14:00:00Z')],
    ['other', record('other', 'Another Maker', '2026-11-20T14:00:00Z', 'featured')],
    ['hidden', record('hidden', 'Private name', '2026-11-20T14:00:00Z', 'archived')],
  ]);
  const votes = { old: '4', fresh: '5', other: '3', hidden: '200' };
  const redis = async ([command, ...args]) => {
    if (command === 'ZCARD') return records.size;
    if (command === 'ZREVRANGE') return [...records.keys()];
    if (command === 'MGET') return args.map(key => {
      const id = key.split(':').at(-1);
      if (key.startsWith('digivated:card:likes:')) return votes[id];
      return JSON.stringify(records.get(id));
    });
    throw new Error('Unexpected Redis command');
  };
  let status, data;
  await makePublicHandler('projects', { redis, now: () => Date.parse(now) })(
    { method: 'GET', url: '/api/projects?view=totals' },
    { setHeader() {}, set statusCode(value) { status = value; }, end(value) { data = JSON.parse(value); } },
  );
  assert.equal(status, 200);
  return data;
}

test('About totals use public launches, distinct maker names and public upvotes', async () => {
  assert.deepEqual(await totals('2026-11-30T15:00:00Z'), { totals: { launches: 3, makers: 2, upvotes: 7 } });
  assert.deepEqual(await totals('2026-12-01T15:00:00Z'), { totals: { launches: 3, makers: 2, upvotes: 12 } });
});
