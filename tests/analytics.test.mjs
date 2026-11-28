import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import assert from 'node:assert/strict';
import test from 'node:test';

const source = readFileSync(new URL('../public/analytics.js', import.meta.url), 'utf8');

function load(hostname, path = '/news?q=private#story') {
  const calls = [];
  const listeners = new Map();
  const head = { appendChild: node => { head.tag = node; } };
  const document = {
    referrer: 'https://search.example/results?q=private',
    querySelector: () => null,
    createElement: () => ({ dataset: {} }),
    addEventListener: (type, callback) => listeners.set(type, callback),
    head,
  };
  const window = {
    location: { hostname, href: `https://${hostname}${path}` },
    gtag: (...args) => calls.push(args),
  };
  runInNewContext(source, { window, document, URL, Date, Element: class {} });
  return { window, calls, listeners, head };
}

test('analytics runs only on the production hostname and removes query data', () => {
  const preview = load('preview.digivated.com');
  assert.equal(preview.calls.length, 0);
  assert.equal(preview.head.tag, undefined);
  const prod = load('digivated.com');
  assert.equal(prod.calls[1][2].page_location, 'https://digivated.com/news');
  assert.equal(prod.calls[1][2].page_referrer, 'https://search.example/results');
  assert.equal(prod.head.tag.async, true);
});

test('product events discard private and unknown details', () => {
  const { window, calls } = load('digivated.com');
  window.digivatedTrack('membership_checkout', { email: 'private@example.com' });
  window.digivatedTrack('news_category_select', { news_category: 'markets', search_term: 'private' });
  window.digivatedTrack('project_open', { project_category: 'AI & Tech', project_id: 'private' });
  window.digivatedTrack('unknown', { email: 'private@example.com' });
  assert.deepEqual(calls.slice(2).map(call => JSON.parse(JSON.stringify([call[1], call[2]]))), [
    ['membership_checkout', {}],
    ['news_category_select', { news_category: 'markets' }],
    ['project_open', { project_category: 'AI & Tech' }],
  ]);
});


test('GA4 receives validated campaign tags without private queries, email or fragments', () => {
  const { calls } = load('digivated.com', '/discover?utm_source=invstr&utm_medium=referral&utm_campaign=weekly_launches&utm_content=partner_card&utm_term=private&email=maker@example.com#private');
  assert.equal(calls[1][2].page_location, 'https://digivated.com/discover?utm_source=invstr&utm_medium=referral&utm_campaign=weekly_launches&utm_content=partner_card');
  const dirty = load('digivated.com', '/?utm_source=private%40example.com&utm_campaign=%3Cscript%3E');
  assert.equal(dirty.calls[1][2].page_location, 'https://digivated.com/');
});
