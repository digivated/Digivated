// Static core sitemap for local preview. Vercel deletes this file and serves
// the runtime copy, which includes live launches, categories, and creators.
import resources from '../data/resources.json';
import { collectSitemapEntries, renderSitemap, splitSitemap } from '../../server/sitemap.mjs';

export async function GET() {
  const entries = await collectSitemapEntries({ resources, env: process.env });
  return new Response(renderSitemap(splitSitemap(entries).core), {
    headers: { 'Content-Type': 'application/xml; charset=utf-8' },
  });
}
