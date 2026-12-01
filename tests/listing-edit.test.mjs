import test from 'node:test';
import assert from 'node:assert/strict';
import { validateEdit } from '../server/admin-store.mjs';
import { launchFields } from '../server/launch-pages.mjs';
import { allowsListingEdit, buildOwnerEdit } from '../server/listing-edit.mjs';

const png = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aFJkAAAAASUVORK5CYII=';
const row = {
  id: 'project-one', revision: 2, name: 'Same name', creator: 'Creator', email: 'owner@example.com',
  description: 'An independent project to help creators build.', url: 'https://example.com', category: 'Apps',
  status: 'approved', consent: true, date: '2026-11-01T00:00:00.000Z', image: png, pick: true,
  pagePublished: true,
  page: { bio: 'Bio', alt: '', ctaLabel: 'Visit project', ctaUrl: 'https://example.com', consent: true, gallery: [{ image: png, alt: 'Settings screen' }] },
};

test('an owner edit cannot rename, unpublish, or change status', () => {
  const edit = buildOwnerEdit(row, { description: 'A clearer tagline for the same launch.', status: 'featured', name: 'Hacked', gallery: [{ keep: 0, alt: 'Settings screen' }, { image: png, alt: 'Second shot' }] });
  assert.equal(edit.name, 'Same name');
  assert.equal(edit.status, 'approved');
  assert.equal(edit.preservePublication, true);
  const saved = validateEdit('submission', edit, row);
  assert.equal(saved.pagePublished, true);
  assert.equal(saved.description, 'A clearer tagline for the same launch.');
  assert.equal(saved.page.gallery.length, 2);
  assert.equal(saved.name, 'Same name');
  assert.equal(saved.status, 'approved');
  assert.equal(saved.pick, true);
});

test('a page save without the owner flag still unpublishes when it is not explicitly published', () => {
  const edit = buildOwnerEdit(row, { description: row.description, gallery: [{ keep: 0 }] });
  const fields = launchFields({ ...edit, preservePublication: false }, row);
  assert.equal(fields.pagePublished, false);
  assert.equal(launchFields({ page: edit.page, url: row.url, status: row.status }, row).pagePublished, false);
});

test('listing edits stay on the same site', () => {
  const headers = { 'content-type': 'application/json', origin: 'https://digivated.com' };
  assert.equal(allowsListingEdit({ headers }, {}), true);
  assert.equal(allowsListingEdit({ headers: { ...headers, 'sec-fetch-site': 'cross-site' } }, {}), false);
  assert.equal(allowsListingEdit({ headers: { ...headers, origin: 'https://evil.example' } }, { VERCEL: '1', VERCEL_ENV: 'production' }), false);
  assert.equal(allowsListingEdit({ headers: { ...headers, origin: 'http://127.0.0.1:4321' } }, { VERCEL: '0' }), true);
});
