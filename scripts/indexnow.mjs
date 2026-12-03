// Optional IndexNow ping. The key file in public/ is public by design.
// This does not run during the site build. Set INDEXNOW_PING=1 to send it.
import { readdirSync, readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { publicPagePaths } from '../src/data/public-pages.mjs';

const ORIGIN = 'https://digivated.com';

export function indexNowKey() {
  const names = readdirSync(new URL('../public/', import.meta.url)).filter(name => /^[a-f0-9]{32}\.txt$/.test(name));
  if (names.length !== 1) throw new Error('Expected one IndexNow key file in public/.');
  const key = names[0].slice(0, -4);
  const body = readFileSync(new URL(`../public/${names[0]}`, import.meta.url), 'utf8').trim();
  if (body !== key) throw new Error('IndexNow key file does not match its name.');
  return key;
}

export function indexNowPayload(key = indexNowKey(), paths = publicPagePaths) {
  const urlList = paths
    .filter(path => typeof path === 'string' && path.startsWith('/') && !path.startsWith('//'))
    .filter(path => !/^\/(?:admin|api|dashboard|login|account|inbox|checkout)(?:\/|$)/.test(path))
    .map(path => new URL(path, ORIGIN).href);
  return { host: 'digivated.com', key, keyLocation: `${ORIGIN}/${key}.txt`, urlList };
}

export async function pingIndexNow(fetchImpl = fetch) {
  const payload = indexNowPayload();
  const response = await fetchImpl('https://api.indexnow.org/indexnow', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
    body: JSON.stringify(payload),
    signal: AbortSignal.timeout(8000),
  });
  return { status: response.status, count: payload.urlList.length };
}

const isMain = process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href;
if (isMain) {
  if (process.env.INDEXNOW_PING !== '1') {
    console.info('IndexNow ping skipped. Set INDEXNOW_PING=1 to notify Bing.');
  } else {
    pingIndexNow()
      .then(result => console.info(`IndexNow ping finished with status ${result.status} for ${result.count} URLs.`))
      .catch(() => {
        console.info('IndexNow ping failed. The site is unchanged.');
        process.exitCode = 0;
      });
  }
}
