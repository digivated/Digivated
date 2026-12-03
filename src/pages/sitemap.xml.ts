// Local preview and CI serve this static copy. On Vercel the file is removed
// and /sitemap.xml is rewritten to the runtime function, which adds live URLs.
import resources from '../data/resources.json';
import { collectSitemapEntries, renderSitemapIndex, splitSitemap } from '../../server/sitemap.mjs';

export async function GET() {
  const entries = await collectSitemapEntries({ resources, env: process.env });
  const { core, news } = splitSitemap(entries);
  console.info(`sitemap: ${core.length} core urls, ${news.length} news urls`);
  const xml = renderSitemapIndex([
    'https://digivated.com/sitemap-core.xml',
    ...(news.length ? ['https://digivated.com/sitemap-news.xml'] : []),
  ]);
  return new Response(xml, {
    headers: { 'Content-Type': 'application/xml; charset=utf-8' },
  });
}
