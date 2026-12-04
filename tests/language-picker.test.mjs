import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { siteLanguages } from '../src/data/languages.mjs';

const config = JSON.parse(await readFile(new URL('../vercel.json', import.meta.url), 'utf8'));
const pageRules = config.headers.filter(rule => rule.source.includes('video-player|invstr'));
const csp = rule => rule.headers.find(h => h.key === 'Content-Security-Policy').value;
const directive = (value, name) => value.split(';').map(s => s.trim()).find(s => s.startsWith(name + ' ')) || '';

test('visitors who never pick a language keep the strict policy with no inline scripts', () => {
  const strict = pageRules.find(rule => rule.missing?.some(m => m.type === 'cookie' && m.key === 'googtrans'));
  assert.ok(strict, 'strict rule applies when the googtrans cookie is missing');
  assert.doesNotMatch(directive(csp(strict), 'script-src'), /unsafe-inline|translate/);
});

test('the translated policy only adds what the translator needs and keeps the rest', () => {
  const strict = pageRules.find(rule => rule.missing);
  const translated = pageRules.find(rule => rule.has?.some(h => h.type === 'cookie' && h.key === 'googtrans'));
  assert.ok(translated, 'translated rule applies only when the googtrans cookie is present');
  assert.equal(pageRules.length, 2);
  for (const name of ['default-src', 'object-src', 'base-uri', 'frame-ancestors', 'form-action', 'font-src']) {
    assert.equal(directive(csp(translated), name), directive(csp(strict), name), name);
  }
  assert.match(directive(csp(translated), 'script-src'), /https:\/\/translate\.google\.com/);
  assert.equal(translated.headers.find(h => h.key === 'X-Frame-Options').value, 'DENY');
});

test('the picker lists English first and each language in its own name', async () => {
  assert.deepEqual(siteLanguages[0], ['en', 'English']);
  assert.ok(siteLanguages.length >= 10);
  assert.equal(new Set(siteLanguages.map(([code]) => code)).size, siteLanguages.length);
  const footer = await readFile(new URL('../src/components/SiteFooter.astro', import.meta.url), 'utf8');
  assert.match(footer, /<LanguagePicker\/>/);
});

test('the header carries a compact icon-only picker with its own list id', async () => {
  const header = await readFile(new URL('../src/components/SiteHeader.astro', import.meta.url), 'utf8');
  assert.match(header, /<LanguagePicker variant="icon"\/>/);
  const picker = await readFile(new URL('../src/components/LanguagePicker.astro', import.meta.url), 'utf8');
  assert.match(picker, /dg-lang-list-header/);
});
