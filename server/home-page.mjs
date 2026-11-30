import { readFile } from 'node:fs/promises';
import { renderHome } from './home-render.mjs';
import { fairStart } from '../src/lib/launch-calendar.mjs';

// Read the board through the same handler as /api/projects?ranking=1, so the first paint
// carries exactly the public data the browser would fetch.
async function loadRanking(env) {
  const { makePublicHandler } = await import('./public-community.mjs');
  const handler = makePublicHandler('projects', { env });
  const items = [];
  const seen = new Set();
  let offset = 0;
  while (offset != null && !seen.has(offset) && seen.size < 30) {
    seen.add(offset);
    const page = await new Promise((resolve, reject) => {
      const res = { statusCode: 200, setHeader() {}, end(body) { this.statusCode === 200 ? resolve(JSON.parse(body)) : reject(new Error('Board unavailable.')); } };
      Promise.resolve(handler({ method: 'GET', url: `/api/projects?ranking=1&offset=${offset}`, headers: {} }, res)).catch(reject);
    });
    items.push(...(page.items || []));
    offset = page.next;
  }
  return items;
}

const timeout = (promise, ms) => Promise.race([promise, new Promise((_, reject) => setTimeout(() => reject(new Error('Timed out.')), ms))]);

export function makeHomePageHandler(deps = {}) {
  return async (req, res) => {
    res.setHeader('Content-Type', 'text/html; charset=utf-8');
    res.setHeader('X-Content-Type-Options', 'nosniff');
    if (!['GET', 'HEAD'].includes(req.method)) { res.statusCode = 405; res.setHeader('Allow', 'GET, HEAD'); res.end(); return; }
    const env = deps.env || process.env;
    let template;
    try { template = deps.template || await readFile(new URL('./generated/home.html', import.meta.url), 'utf8'); }
    catch { res.statusCode = 503; res.setHeader('Retry-After', '30'); res.setHeader('Cache-Control', 'no-store'); res.end('<!doctype html><title>Digivated</title><p>Digivated is reloading. Please refresh in a moment.</p>'); return; }
    let html = template;
    let fresh = false;
    try {
      if (deps.loadProjects || env.SUBMISSIONS_REDIS_REST_URL) {
        const now = (deps.now || Date.now)();
        const projects = await timeout((deps.loadProjects || loadRanking)(env), 4000);
        html = renderHome(template, projects, { fair: fairStart(now).active, now });
        fresh = true;
      }
    } catch { /* The static page still works: home-board.js loads the launches in the browser. */ }
    res.statusCode = 200;
    res.setHeader('Cache-Control', fresh ? 'public, max-age=0, s-maxage=60, stale-while-revalidate=300' : 'public, max-age=0, s-maxage=10');
    res.end(req.method === 'HEAD' ? '' : html);
  };
}
