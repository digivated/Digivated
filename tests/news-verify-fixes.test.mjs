import test from 'node:test';
import assert from 'node:assert/strict';
import {collectCandidates,verifyArticle,parseFeed,NEWS_SOURCES} from '../server/news-sources.mjs';

const when='Wed, 25 Nov 2026 10:00:00 GMT';
const para='The Federal Reserve Board on Wednesday announced a long enough first paragraph of source text for the check to use as evidence.';

test('the headline can match any of the page titles, not only the first heading',()=>{
 const fed=NEWS_SOURCES.find(s=>s.id==='fed');
 const [candidate]=parseFeed(`<rss><channel><item><title>Federal Reserve announces new policy tool</title><link>https://www.federalreserve.gov/newsevents/pressreleases/other20261125a.htm</link><description>${para}</description><pubDate>${when}</pubDate></item></channel></rss>`,fed);
 const html=`<html><head><title>Federal Reserve Board - Press release</title><meta property="og:title" content="Federal Reserve announces new policy tool"><meta property="article:published_time" content="2026-11-25T10:00:00Z"></head><body><main><h1>Federal Reserve Board</h1><h1>Federal Reserve announces new policy tool</h1><p>${para}</p></main></body></html>`;
 assert.equal(verifyArticle(candidate,html).evidence.headlineMatched,true);
 const wrong=html.replace('<h1>Federal Reserve announces new policy tool</h1>','').replace('og:title" content="Federal Reserve announces new policy tool"','og:title" content="Something else entirely"');
 assert.equal(verifyArticle(candidate,wrong).evidence.headlineMatched,false);
});

test('a feed summary cut off with an ellipsis is checked against the article text',()=>{
 const source=NEWS_SOURCES.find(s=>s.id==='securityweek');
 const summary='Attackers exploited a flaw in a widely used firewall product to gain access to customer networks over several weeks';
 const [candidate]=parseFeed(`<rss><channel><item><title>Firewall flaw exploited in attacks</title><link>https://www.securityweek.com/firewall-flaw-exploited-in-attacks/</link><description>${summary} […]</description><pubDate>${when}</pubDate></item></channel></rss>`,source);
 const html=`<html><head><meta property="article:published_time" content="2026-11-25T10:00:00Z"></head><body><h1>Firewall flaw exploited in attacks</h1><div>${summary}, according to researchers who tracked the activity.</div></body></html>`;
 assert.equal(verifyArticle(candidate,html).evidence.summarySupported,true);
 assert.equal(verifyArticle(candidate,html.replace(summary,'Different words that do not match the feed at all, so this cannot be supported by the page')).evidence.summarySupported,false);
});

test('redirects are followed only to another allowlisted article of the same source',async()=>{
 const feed=`<rss><channel><item><title>Story about stocks and markets today</title><link>https://www.cnbc.com/2026/11/25/story-a.html</link><description>Summary of the story with plenty of words to be useful here for readers.</description><pubDate>${when}</pubDate></item></channel></rss>`;
 const make=location=>async url=>{
  if(!url.includes('cnbc.com'))return {ok:false,status:404,headers:{get:()=>null}};
  if(url.includes('view.xml'))return {ok:true,status:200,headers:{get:()=>null},text:async()=>feed};
  if(url.endsWith('story-a.html'))return {ok:false,status:301,headers:{get:name=>name==='location'?location:null}};
  return {ok:true,status:200,headers:{get:()=>null},text:async()=>'<html><body><h1>Story about stocks and markets today</h1></body></html>'};
 };
 const now=Date.parse('2026-11-25T12:00:00Z');
 const good=await collectCandidates({fetcher:make('https://www.cnbc.com/2026/11/25/story-b.html'),now});
 const mine=good.candidates.find(c=>c.sourceId==='cnbc-finance');
 assert.equal(mine.evidence.articleUrl,'https://www.cnbc.com/2026/11/25/story-a.html');
 assert.ok(!mine.evidence.verificationReasons.includes('article_fetch_source_url_not_allowed'));
 const bad=await collectCandidates({fetcher:make('https://evil.example/story'),now});
 const status=bad.sources.find(s=>s.id==='cnbc-finance');
 assert.equal(status.why.article_fetch_source_url_not_allowed,1);
});

test('a feed standfirst is supported by the same article page\'s own description metadata',()=>{
 const source=NEWS_SOURCES.find(s=>s.id==='securityweek');
 const standfirst='An account tied to a hacking group announced the return of the group, as researchers spot possible links between two crews';
 const [candidate]=parseFeed(`<rss><channel><item><title>Hacking group claims comeback</title><link>https://www.securityweek.com/hacking-group-claims-comeback/</link><description>${standfirst}.</description><pubDate>${when}</pubDate></item></channel></rss>`,source);
 const page=meta=>`<html><head><meta property="article:published_time" content="2026-11-25T10:00:00Z">${meta}</head><body><h1>Hacking group claims comeback</h1><div>Short.</div></body></html>`;
 const ok=verifyArticle(candidate,page(`<meta property="og:description" content="${standfirst}.">`));
 assert.equal(ok.evidence.summarySupported,true);
 assert.match(ok.sourceText,/hacking group/);
 assert.equal(verifyArticle(candidate,page('<meta property="og:description" content="Something unrelated that the feed does not say about this article at all, sixty characters or more.">')).evidence.summarySupported,false);
 assert.equal(verifyArticle(candidate,page('')).evidence.summarySupported,false);
});

test('PR Newswire is paused because every article answers HTTP 403',()=>{
 assert.equal(NEWS_SOURCES.find(s=>s.id==='prnewswire-earnings').paused,true);
});

test('Stack Overflow publication time comes from the article header, not related stories',()=>{
 const source=NEWS_SOURCES.find(s=>s.id==='stackoverflow');
 const [candidate]=parseFeed(`<rss><item><title>New developer tools are available</title><link>https://stackoverflow.blog/2026/11/25/new-developer-tools/</link><description>${para}</description><pubDate>${when}</pubDate></item></rss>`,source);
 const header='<header><h1>New developer tools are available</h1><time datetime="2026-11-25T10:00:00Z" itemprop="datePublished">November 25</time></header>';
 const body=`<p>${para}</p><time datetime="2026-11-25T10:00:00Z" itemprop="datePublished">Related story</time>`;
 assert.equal(verifyArticle(candidate,`<main>${header}${body}</main>`).evidence.verified,true);
 assert.equal(verifyArticle(candidate,`<main>${header.replace('2026-11-25T10:00:00Z','2026-11-24T10:00:00Z')}${body}</main>`).evidence.originalPublicationTimeConfirmed,false);
});

test('discovery feeds verify original articles and leave publisher feeds independent',async()=>{
 const source=NEWS_SOURCES.find(s=>s.id==='the-decoder');
 const url='https://the-decoder.com/ai-model-launch/';
 const duplicate='https://the-decoder.com/ai-model-from-publisher-feed/';
 const undated='https://the-decoder.com/ai-model-without-a-date/';
 const techmemeUrl='https://the-decoder.com/ai-research-on-techmeme/';
 const lobstersUrl='https://the-decoder.com/ai-research-on-lobsters/';
 const unknown='https://unknown.example/ai-launch/';
 const headline='Researchers launch a new AI model';
 const summary='The model adds support for several new languages and is available to researchers beginning today. This release also includes new evaluation results.';
 const item=(link,title)=>`<item><title>${title}</title><link>${link}</link><pubDate>${when}</pubDate></item>`;
 const rss=(...items)=>`<rss><channel>${items.join('')}</channel></rss>`;
 const timestamp='2026-11-24T10:00:00Z',now=Date.parse('2026-11-25T12:00:00Z');
 const response=(text,status=200)=>new Response(text,{status});
 const fetches=[];
 const makeFetcher=hackerNewsAvailable=>async address=>{
  fetches.push(address);
  if(address==='https://news.ycombinator.com/rss')return hackerNewsAvailable?response(rss(item(`${url}?untrusted=1`,'A different submission title'),item(duplicate,headline),item(undated,headline),item(unknown,headline))):response('',503);
  if(address==='https://lobste.rs/rss')return response(rss(item(url,'Same story'),item(lobstersUrl,'Lobsters title')));
  if(address==='https://www.techmeme.com/feed.xml')return response(rss(`<item><title>Techmeme headline</title><link>https://www.techmeme.com/story</link><description><![CDATA[<p><a href="${unknown}">Publisher</a><b><a href="${techmemeUrl}">Story</a></b></p>]]></description></item>`));
  if(address===source.feedUrl)return response(rss(item(duplicate,headline)));
  if([url,duplicate,undated,techmemeUrl,lobstersUrl].includes(address)){
   const date=address===undated?'':`<meta property="article:published_time" content="${timestamp}">`;
   return response(`<html><head>${date}<meta property="og:title" content="${headline}"></head><body><main><h1>${headline}</h1><p>${summary}</p></main></body></html>`);
  }
  return response('',404);
 };
 const result=await collectCandidates({fetcher:makeFetcher(true),now});
 const discovered=result.candidates.find(candidate=>candidate.sourceUrl===url);
 assert.equal(discovered.sourceName,source.name);
 assert.equal(discovered.headline,headline);
 assert.equal(discovered.sourcePublishedAt,new Date(timestamp).toISOString());
 assert.equal(discovered.evidence.feedPublishedAt,null);
 assert.equal(discovered.evidence.verified,true);
 assert.equal(result.candidates.filter(candidate=>candidate.sourceUrl===duplicate).length,1);
 assert.equal(result.candidates.some(candidate=>candidate.sourceUrl===undated),false);
 assert.equal(result.candidates.filter(candidate=>candidate.sourceUrl===url).length,1);
 assert.equal(result.candidates.find(candidate=>candidate.sourceUrl===techmemeUrl).evidence.feedUrl,'https://www.techmeme.com/feed.xml');
 assert.equal(result.candidates.find(candidate=>candidate.sourceUrl===lobstersUrl).evidence.feedUrl,'https://lobste.rs/rss');
 assert.equal(fetches.includes(unknown),false);
 assert.equal(fetches.includes('https://www.techmeme.com/story'),false);
 assert.deepEqual(result.discovery.hackerNews,{status:'ok',matched:2,checked:2,verified:1});
 assert.deepEqual(result.discovery.lobsters,{status:'ok',matched:1,checked:1,verified:1});
 assert.deepEqual(result.discovery.techmeme,{status:'ok',matched:1,checked:1,verified:1});
 const unavailable=await collectCandidates({fetcher:makeFetcher(false),now});
 assert.equal(unavailable.discovery.hackerNews.status,'unavailable');
 assert.equal(unavailable.discovery.techmeme.verified,1);
 assert.ok(unavailable.candidates.some(candidate=>candidate.sourceUrl===duplicate));
});

test('Reuters discovery verifies an original article without a Reuters RSS feed',()=>{
 const source=NEWS_SOURCES.find(s=>s.id==='reuters-tech');
 const link='https://www.reuters.com/world/asia-pacific/samsung-robot-debut-2026-11-29/';
 const headline='Samsung gears up for debut of its first humanoid robot';
 const [candidate]=parseFeed(`<rss><item><title>${headline}</title><link>${link}</link></item></rss>`,source);
 const html=`<main><h1>${headline}</h1><meta property="article:published_time" content="2026-11-29T03:31:52Z"><div data-testid="paragraph-0">Samsung showed its robot prototype to its board last week and plans to debut the robot at an industry trade show in January, a person familiar with the plans said.</div></main>`;
 const verified=verifyArticle(candidate,html);
 assert.equal(verified.evidence.verified,true);
 assert.equal(verified.sourcePublishedAt,'2026-11-29T03:31:52.000Z');
 assert.equal(verifyArticle(candidate,html.replace('content="2026-11-29T03:31:52Z"','content=""')).evidence.verified,false);
});

test('a Guardian update timestamp cannot replace the first-publication dateline',()=>{
 const source=NEWS_SOURCES.find(s=>s.id==='guardian-tech');
 const [candidate]=parseFeed('<rss><item><title>New AI research published</title><link>https://www.theguardian.com/technology/2026/nov/28/new-ai-research</link></item></rss>',source);
 const html=`<main><h1>New AI research published</h1><meta property="article:published_time" content="2026-11-28T20:00:47Z"><details data-gu-name="dateline"><summary>Sat 28 Nov 2026 15.00 EST</summary>First published on Sat 28 Nov 2026 11.46 EST</details><p>${para}</p></main>`;
 assert.equal(verifyArticle(candidate,html).evidence.verified,false);
 const verified=verifyArticle(candidate,html.replace('20:00:47','16:46:27'));
 assert.equal(verified.evidence.verified,true);
 assert.equal(verified.sourcePublishedAt,'2026-11-28T16:46:27.000Z');
});
