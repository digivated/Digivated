import {createHash} from 'node:crypto';

// Approved official, reporting and issuer feeds. Candidate URLs cannot expand this allowlist.
export const NEWS_SOURCES=Object.freeze([
 {id:'fed',name:'Federal Reserve',feedUrl:'https://www.federalreserve.gov/feeds/press_all.xml',hosts:['www.federalreserve.gov'],category:'markets'},
 {id:'sec',name:'U.S. Securities and Exchange Commission',feedUrl:'https://www.sec.gov/news/pressreleases.rss',hosts:['www.sec.gov'],category:'markets'},
 {id:'google',name:'Google',feedUrl:'https://blog.google/rss/',hosts:['blog.google'],category:'ai-tech'},
 {id:'openai',name:'OpenAI',feedUrl:'https://openai.com/news/rss.xml',hosts:['openai.com'],category:'ai-tech'},
 {id:'microsoft-security',name:'Microsoft Security',feedUrl:'https://www.microsoft.com/en-us/security/blog/feed/',hosts:['www.microsoft.com'],category:'security'},
 {id:'github',name:'GitHub',feedUrl:'https://blog.github.com/changelog/feed/',hosts:['blog.github.com','github.blog'],category:'indie-building'},
 {id:'vercel',name:'Vercel',feedUrl:'https://vercel.com/atom',hosts:['vercel.com'],category:'indie-building'},
 {id:'supabase',name:'Supabase',feedUrl:'https://supabase.com/rss.xml',hosts:['supabase.com'],category:'indie-building'},
 {id:'stripe',name:'Stripe',feedUrl:'https://stripe.com/blog/feed.rss',hosts:['stripe.com'],category:'indie-building'},
 {id:'cloudflare',name:'Cloudflare',feedUrl:'https://blog.cloudflare.com/rss/',hosts:['blog.cloudflare.com'],category:'ai-tech'},
 {id:'techcrunch-startups',name:'TechCrunch Startups',feedUrl:'https://techcrunch.com/category/startups/feed/',hosts:['techcrunch.com'],category:'indie-building',sourceType:'independent-reporting'},
 {id:'ghost',name:'Ghost',feedUrl:'https://ghost.org/changelog/rss/',hosts:['ghost.org'],category:'indie-building'},
 {id:'tech-eu',name:'Tech.eu',feedUrl:'https://tech.eu/feed/',hosts:['tech.eu'],category:'indie-building',sourceType:'independent-reporting'},
 {id:'betakit',name:'BetaKit',feedLimit:2_000_000,feedUrl:'https://betakit.com/feed/',hosts:['betakit.com'],category:'indie-building',sourceType:'independent-reporting'},
 {id:'thenextweb',name:'The Next Web',feedUrl:'https://thenextweb.com/feed',hosts:['thenextweb.com'],category:'indie-building',sourceType:'independent-reporting'},
 {id:'engadget',name:'Engadget',feedUrl:'https://www.engadget.com/rss.xml',hosts:['www.engadget.com'],category:'ai-tech',sourceType:'independent-reporting'},
 {id:'npr-business',name:'NPR Business',feedUrl:'https://feeds.npr.org/1006/rss.xml',hosts:['www.npr.org'],category:'markets',sourceType:'independent-reporting',timeout:20000},
 {id:'techcrunch',name:'TechCrunch',feedUrl:'https://techcrunch.com/feed/',hosts:['techcrunch.com'],category:'ai-tech',sourceType:'independent-reporting'},
 {id:'ars-technica',name:'Ars Technica',feedUrl:'https://feeds.arstechnica.com/arstechnica/technology-lab',hosts:['arstechnica.com'],category:'ai-tech',sourceType:'independent-reporting'},
 {id:'the-verge',name:'The Verge',feedUrl:'https://www.theverge.com/rss/index.xml',hosts:['www.theverge.com'],category:'ai-tech',sourceType:'independent-reporting'},
 {id:'bleepingcomputer',name:'BleepingComputer',feedUrl:'https://www.bleepingcomputer.com/feed/',hosts:['www.bleepingcomputer.com'],category:'security',sourceType:'independent-reporting'},
 {id:'securityweek',name:'SecurityWeek',feedUrl:'https://www.securityweek.com/feed/',hosts:['www.securityweek.com'],category:'security',sourceType:'independent-reporting'},
 {id:'the-register',name:'The Register',feedUrl:'https://api.theregister.com/api/v1/article?orderBy=published&site_id=2&remapper=rss&query=tag:security',hosts:['www.theregister.com'],category:'security',sourceType:'independent-reporting'},
 {id:'cnbc-finance',name:'CNBC',feedUrl:'https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664',hosts:['www.cnbc.com'],category:'markets',sourceType:'independent-reporting',feedTimeIsModified:true},
 {id:'cnbc-economy',name:'CNBC',feedUrl:'https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=20910258',hosts:['www.cnbc.com'],category:'markets',sourceType:'independent-reporting',feedTimeIsModified:true},
 {id:'cnbc-earnings',name:'CNBC',feedUrl:'https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=15839135',hosts:['www.cnbc.com'],category:'markets',sourceType:'independent-reporting',feedTimeIsModified:true},
 {id:'guardian-markets',name:'The Guardian',feedUrl:'https://www.theguardian.com/business/stock-markets/rss',hosts:['www.theguardian.com'],category:'markets',sourceType:'independent-reporting'},
 {id:'guardian-business',name:'The Guardian',feedUrl:'https://www.theguardian.com/uk/business/rss',hosts:['www.theguardian.com'],category:'markets',sourceType:'independent-reporting'},
 {id:'wired-business',name:'WIRED Business',feedUrl:'https://www.wired.com/feed/category/business/latest/rss',hosts:['www.wired.com'],category:'ai-tech',sourceType:'independent-reporting'},
 {id:'mit-tr',name:'MIT Technology Review',feedUrl:'https://www.technologyreview.com/feed/',hosts:['www.technologyreview.com'],category:'ai-tech',sourceType:'independent-reporting'},
 {id:'mozilla',name:'Mozilla',feedUrl:'https://blog.mozilla.org/en/feed/',hosts:['blog.mozilla.org'],category:'ai-tech'},
 {id:'huggingface',name:'Hugging Face Blog',feedUrl:'https://huggingface.co/blog/feed.xml',hosts:['huggingface.co'],category:'ai-tech'},
 {id:'stackoverflow',name:'Stack Overflow Blog',feedUrl:'https://stackoverflow.blog/feed/',hosts:['stackoverflow.blog'],category:'indie-building'},
 {id:'raycast',name:'Raycast Changelog',feedUrl:'https://www.raycast.com/changelog/feed.xml',hosts:['www.raycast.com'],category:'ai-tech'},
 {id:'docker-blog',name:'Docker Blog',feedUrl:'https://www.docker.com/feed/',hosts:['www.docker.com'],category:'ai-tech'},
 {id:'netlify-changelog',name:'Netlify Changelog',feedUrl:'https://www.netlify.com/changelog/feed.xml',hosts:['www.netlify.com'],category:'ai-tech'},
 {id:'neon-blog',name:'Neon Blog',feedUrl:'https://neon.com/blog/rss.xml',hosts:['neon.com'],category:'ai-tech'},
 {id:'sentry-changelog',name:'Sentry Changelog',feedUrl:'https://sentry.io/changelog/feed.xml',hosts:['sentry.io'],category:'ai-tech'},
 {id:'the-decoder',name:'The Decoder',feedUrl:'https://the-decoder.com/feed/',hosts:['the-decoder.com'],category:'ai-tech',sourceType:'independent-reporting'},
 {id:'cnbc-tech',name:'CNBC Tech',feedUrl:'https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=19854910',hosts:['www.cnbc.com'],category:'ai-tech',sourceType:'independent-reporting',articleLimit:2_400_000,feedTimeIsModified:true},
 {id:'guardian-tech',name:'The Guardian',feedUrl:'https://www.theguardian.com/us/technology/rss',hosts:['www.theguardian.com'],category:'ai-tech',sourceType:'independent-reporting'},
 {id:'reuters-tech',name:'Reuters',hosts:['www.reuters.com'],category:'ai-tech',sourceType:'independent-reporting'},
 {id:'marketwatch',name:'MarketWatch',paused:true,feedUrl:'https://feeds.content.dowjones.io/public/rss/mw_marketpulse',hosts:['www.marketwatch.com'],category:'markets',sourceType:'independent-reporting'},
 {id:'barchart',name:'Barchart',paused:true,feedUrl:'https://www.barchart.com/news/rss/financials',hosts:['www.barchart.com'],category:'markets',sourceType:'independent-reporting',articleLimit:2_400_000},
 {id:'venturebeat',name:'VentureBeat',paused:true,feedUrl:'https://venturebeat.com/feed',hosts:['venturebeat.com'],category:'ai-tech',sourceType:'independent-reporting'},
 {id:'geekwire',name:'GeekWire',feedUrl:'https://www.geekwire.com/feed/',hosts:['www.geekwire.com'],category:'ai-tech',sourceType:'independent-reporting'},
 {id:'alternativeto',name:'AlternativeTo News',paused:true,feedUrl:'https://alternativeto.net/feeds/news/',hosts:['alternativeto.net'],category:'indie-building',sourceType:'independent-reporting'},
 {id:'nasdaq-markets',name:'Nasdaq',paused:true,feedUrl:'https://www.nasdaq.com/feed/rssoutbound?category=Markets',hosts:['www.nasdaq.com'],category:'markets',sourceType:'independent-reporting'},
 {id:'prnewswire-earnings',name:'PR Newswire',paused:true,feedUrl:'https://www.prnewswire.com/rss/financial-services-latest-news/earnings-list.rss',hosts:['www.prnewswire.com'],category:'markets',sourceType:'issuer-release'},
 {id:'globenewswire',name:'GlobeNewswire',paused:true,feedUrl:'https://www.globenewswire.com/RssFeed/subjectcode/27-Company%20Announcement/feedTitle/GlobeNewswire%20-%20Company%20Announcement',hosts:['www.globenewswire.com'],category:'markets',sourceType:'issuer-release'},
]);
export function extractNewsTickers(text){
 const found=new Map();for(const match of String(text).matchAll(/\b(NASDAQ|NYSE(?:AMERICAN|ARCA)?|TSX(?:V)?|ASX|LSE|OTCQX|OTCQB|OTC)\s*:\s*([A-Z][A-Z0-9.-]{0,11})\b/gi)){
  if(match[2]!==match[2].toUpperCase())continue;
  const symbol=match[2].toUpperCase(),exchange=match[1].toUpperCase();found.set(exchange+':'+symbol,{symbol,exchange});
 }return [...found.values()].slice(0,8);
}
const LIMIT=1600000;
const TIMEOUT=9000;
const DISCOVERY_FEEDS=[
 {id:'hackerNews',feedUrl:'https://news.ycombinator.com/rss'},
 {id:'lobsters',feedUrl:'https://lobste.rs/rss'},
 {id:'techmeme',feedUrl:'https://www.techmeme.com/feed.xml',itemLink:block=>tag(block,'description').match(/<b>\s*<a\b[^>]*\bhref=["']([^"']+)["']/i)?.[1]||''},
];
const USER_AGENT='DigivatedNews/1.0 (+https://digivated.com/news; attributed-source-check)';
const entities={amp:'&',lt:'<',gt:'>',quot:'"',apos:"'",nbsp:' ',rsquo:'’',lsquo:'‘',ldquo:'“',rdquo:'”',ndash:'–',mdash:'—',hellip:'…'};
export function decodeEntities(value=''){
 return String(value).replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g,'$1').replace(/&(#x[\da-f]+|#\d+|[a-z]+);/gi,(full,key)=>{
  if(key[0]!=='#')return entities[key.toLowerCase()]??full;
  const n=key[1]?.toLowerCase()==='x'?parseInt(key.slice(2),16):Number(key.slice(1));
  return Number.isInteger(n)&&n>0&&n<=0x10ffff&&!(n>=0xd800&&n<=0xdfff)?String.fromCodePoint(n):'';
 });
}
export function plainText(value=''){
 return decodeEntities(decodeEntities(value).replace(/<(script|style|noscript|nav|header|footer|aside|form)\b[^>]*>[\s\S]*?<\/\1\s*>/gi,' ').replace(/<[^>]+>/g,' ')).replace(/[\u0000-\u001f\u007f]/g,' ').replace(/\s+/g,' ').trim();
}
export function canonicalNewsUrl(value,source){
 try{
  const u=new URL(decodeEntities(value));
  if(u.protocol!=='https:'||u.username||u.password||(u.port&&u.port!=='443')||!source.hosts.includes(u.hostname))return '';
  if(source.id==='microsoft-security'&&!u.pathname.startsWith('/en-us/security/blog/'))return '';
  if(source.id==='fed'&&!u.pathname.startsWith('/newsevents/pressreleases/'))return '';
  if(source.id==='sec'&&!u.pathname.startsWith('/newsroom/press-releases/'))return '';
  if(source.id==='github'&&!u.pathname.startsWith('/changelog/'))return '';
  if(source.id==='vercel'&&!/^\/(?:blog|changelog)\//.test(u.pathname))return '';
  if(['supabase','stripe'].includes(source.id)&&!u.pathname.startsWith('/blog/'))return '';
  if(source.id==='ghost'&&!u.pathname.startsWith('/changelog/'))return '';
  if(source.id==='tech-eu'&&!/^\/20\d\d\/\d\d\/\d\d\//.test(u.pathname))return '';
  if(source.id==='thenextweb'&&!u.pathname.startsWith('/news/'))return '';
  if(source.id==='npr-business'&&!/^\/20\d\d\/\d\d\/\d\d\//.test(u.pathname))return '';
  if(source.id==='bleepingcomputer'&&!u.pathname.startsWith('/news/'))return '';
  if(source.id==='prnewswire-earnings'&&!u.pathname.startsWith('/news-releases/'))return '';
  if(source.id==='globenewswire'&&!u.pathname.startsWith('/news-release/'))return '';
  if(source.id==='openai'&&!u.pathname.startsWith('/index/'))return '';
  if(source.id==='marketwatch'&&!u.pathname.startsWith('/story/'))return '';
 if(source.id==='barchart'&&!/^\/story\/news\/\d+\/[a-z0-9-]+\/?$/.test(u.pathname))return '';
  if(['cnbc-finance','cnbc-economy','cnbc-earnings','cnbc-tech'].includes(source.id)&&!/^\/20\d\d\/\d\d\/\d\d\/[a-z0-9-]+\.html$/.test(u.pathname))return '';
  if(source.id==='the-register'&&!u.pathname.startsWith('/security/'))return '';
  if(source.id==='wired-business'&&!u.pathname.startsWith('/story/'))return '';
  if(['mit-tr','stackoverflow'].includes(source.id)&&!/^\/20\d\d\/\d\d\/\d\d\//.test(u.pathname))return '';
  if(source.id==='mozilla'&&!u.pathname.startsWith('/en/'))return '';
  if(source.id==='huggingface'&&!u.pathname.startsWith('/blog/'))return '';
  if(source.id==='alternativeto'&&!/^\/news\/20\d\d\/\d\d\/[a-z0-9-]+\/?$/.test(u.pathname))return '';
  if(source.id==='raycast'&&!/^\/changelog\/macos\/\d+(?:-\d+)+\/?$/.test(u.pathname))return '';
  if(source.id==='docker-blog'&&!/^\/blog\/[a-z0-9-]+\/?$/.test(u.pathname))return '';
  if(source.id==='netlify-changelog'&&!/^\/changelog\/[a-z0-9-]+\/?$/.test(u.pathname))return '';
  if(source.id==='neon-blog'&&!/^\/blog\/[a-z0-9-]+\/?$/.test(u.pathname))return '';
  if(source.id==='sentry-changelog'&&!/^\/changelog\/[a-z0-9-]+\/?$/.test(u.pathname))return '';
  if(source.id==='the-decoder'&&!/^\/[a-z0-9]+(?:-[a-z0-9]+)+\/$/.test(u.pathname))return '';
  if(source.id==='venturebeat'&&!/^\/(?:technology|ai|data|security|infrastructure|programming-development)\/[a-z0-9-]+\/?$/.test(u.pathname))return '';
  if(source.id==='guardian-tech'&&!/^\/technology\/20\d\d\/[a-z]{3}\/\d\d\/[a-z0-9-]+\/?$/.test(u.pathname))return '';
  if(source.id==='guardian-markets'&&!/^\/business\/20\d\d\/[a-z]{3}\/\d\d\/[a-z0-9-]+\/?$/.test(u.pathname))return '';
  if(source.id==='guardian-business'&&!/^\/business\/(?:[a-z0-9-]+\/)?20\d\d\/[a-z]{3}\/\d\d\/[a-z0-9-]+\/?$/.test(u.pathname))return '';
  if(source.id==='reuters-tech'&&!/^\/(?:technology|business|world)\/(?:[a-z0-9-]+\/){0,2}[a-z0-9-]+-20\d\d-\d\d-\d\d\/?$/.test(u.pathname))return '';
  if(source.id==='geekwire'&&!/^\/20\d\d\/[a-z0-9-]+\/$/.test(u.pathname))return '';
  if(source.id==='nasdaq-markets'&&!u.pathname.startsWith('/articles/'))return '';
  u.hash='';for(const name of [...u.searchParams.keys()])if(/^(utm_|fbclid$|gclid$)/i.test(name))u.searchParams.delete(name);
  return u.href;
 }catch{return '';}
}
async function getText(url,source,fetcher,limit=LIMIT){
 // Redirects are followed by hand and only to another allowlisted article address of the same source (at most two hops).
 let target=url;
 for(let hop=0;hop<=2;hop++){
  const allowed=target===source.feedUrl||canonicalNewsUrl(target,source);
  if(!allowed)throw new Error('source_url_not_allowed');
  const response=await fetcher(target,{redirect:'manual',cache:'no-store',headers:{'User-Agent':USER_AGENT,Accept:'application/rss+xml,application/atom+xml,text/xml,text/html;q=0.9'},signal:AbortSignal.timeout(source.timeout||TIMEOUT)});
  if(response.status>=300&&response.status<400&&target!==source.feedUrl){
   const next=response.headers?.get?.('location');
   if(!next)throw new Error(`source_http_${response.status}`);
   try{target=new URL(next,target).href;}catch{throw new Error('source_url_not_allowed');}
   continue;
  }
  if(!response.ok)throw new Error(`source_http_${response.status}`);
  if(Number(response.headers?.get?.('content-length')||0)>limit)throw new Error('source_too_large');
  const body=response.body;
  if(body?.getReader){
   const reader=body.getReader(),chunks=[];let size=0;
   try{while(true){const {done,value}=await reader.read();if(done)break;size+=value.length;if(size>limit)throw new Error('source_too_large');chunks.push(value);}}
   finally{try{await reader.cancel();}catch{}}
   return Buffer.concat(chunks).toString('utf8');
  }
  const text=await response.text();if(Buffer.byteLength(text)>limit)throw new Error('source_too_large');return text;
 }
 throw new Error('source_redirect_limit');
}
function tag(block,name){return block.match(new RegExp(`<${name}(?:\\s[^>]*)?>([\\s\\S]*?)<\\/${name}\\s*>`,'i'))?.[1]||'';}
function validTimestamp(raw){
 const value=decodeEntities(raw).trim();
 // Feed retrieval time and Atom updated time never substitute for original publication.
 if(!value||/^\d{4}-\d{2}-\d{2}$/.test(value)||!/(?:GMT|UTC|[+-]\d{2}:?\d{2}|Z)\s*$/i.test(value))return null;
 const time=Date.parse(value);return Number.isFinite(time)?new Date(time).toISOString():null;
}
export function parseFeed(xml,source){
 if(/<!DOCTYPE|<!ENTITY/i.test(xml.replace(/<!\[CDATA\[[\s\S]*?\]\]>/g,'')))throw new Error('xml_entities_not_allowed');
 const entries=[...xml.matchAll(/<(item|entry)\b[^>]*>([\s\S]*?)<\/\1\s*>/gi)].slice(0,50);
 if(!entries.length&&!/<(?:rss|feed)\b/i.test(xml))throw new Error('invalid_feed');
 return entries.flatMap(([,type,block])=>{
  const headline=plainText(tag(block,'title')).slice(0,300);
  const rawUrl=type.toLowerCase()==='item'?(source.itemLink?source.itemLink(block):plainText(tag(block,'link'))):block.match(/<link\b(?=[^>]*\brel=["']alternate["'])[^>]*\bhref=["']([^"']+)["']/i)?.[1]||block.match(/<link\b[^>]*\bhref=["']([^"']+)["']/i)?.[1];
  const sourceUrl=canonicalNewsUrl(rawUrl,source);if(!headline||!sourceUrl)return [];
  const rawTime=tag(block,type.toLowerCase()==='item'?'pubDate':'published');
  const description=plainText(tag(block,'description')||tag(block,'summary')).replace(/The post .* appeared first on .*$/i,'').trim().slice(0,1800);
  return [{sourceId:source.id,sourceName:source.name,sourceUrl,sourcePublishedAt:validTimestamp(rawTime),originalTimeValue:plainText(rawTime),headline,feedSummary:description,category:source.category,sourceType:source.sourceType||'official-publisher'}];
 });
}
const words=s=>plainText(s).toLowerCase().match(/[\p{L}\p{N}]{3,}/gu)||[];
function supported(snippet,text){
 const wanted=[...new Set(words(snippet))],available=new Set(words(text));
 return wanted.length>=6&&wanted.filter(word=>available.has(word)).length/wanted.length>=.84;
}
function metadata(html){
 const metas=[];for(const [,attributes] of html.matchAll(/<meta\b([^>]+)>/gi)){
  const values={};for(const [,key,value]of attributes.matchAll(/([\w:-]+)\s*=\s*["']([^"']*)["']/g))values[key.toLowerCase()]=decodeEntities(value);
  metas.push(values);
 }
 return metas;
}
export function verifyArticle(candidate,html,checkedAt=new Date().toISOString()){
 const source=NEWS_SOURCES.find(s=>s.id===candidate.sourceId);if(!source||!canonicalNewsUrl(candidate.sourceUrl,source))throw new Error('source_url_not_allowed');
 const metas=metadata(html),titles=[...html.matchAll(/<h1\b[^>]*>([\s\S]*?)<\/h1\s*>/gi)].map(m=>plainText(m[1])).concat(metas.filter(m=>['og:title','twitter:title'].includes((m.property||m.name||'').toLowerCase())).map(m=>plainText(m.content||'')),plainText(tag(html,'title'))).filter(Boolean);
 const article=html.match(/<article\b[^>]*>([\s\S]*?)<\/article>/i)?.[1];
 const scope=(source.id==='raycast'?article:html.match(/<main\b[^>]*>([\s\S]*?)<\/main>/i)?.[1]||article)||html;
 const text=plainText(scope).slice(0,70000);
 const dates=[...html.matchAll(/["']datePublished["']\s*:\s*["']([^"']+)["']/gi)].map(m=>validTimestamp(m[1]));
 dates.push(...metas.filter(m=>['article:published_time','date','dc.date','dcterms.created','datepublished'].includes((m.property||m.name||'').toLowerCase())).map(m=>validTimestamp(m.content)));
 // Neon's RSS supplies the timezone absent from its article publication metadata.
 if(source.id==='neon-blog'&&candidate.sourcePublishedAt){
  const articleTime=metas.find(m=>m.property==='article:published_time')?.content;
  if(articleTime===candidate.sourcePublishedAt.slice(0,19))dates.push(candidate.sourcePublishedAt);
 }
 if(source.id==='stackoverflow'){
  const header=scope.match(/<header\b[^>]*>([\s\S]*?)<\/header>/i)?.[1]||'';
  const published=header.match(/<time\b(?=[^>]*\bitemprop=["']datePublished["'])[^>]*\bdatetime=["']([^"']+)["']/i)?.[1];
  if(published)dates.push(validTimestamp(published));
 }
 const guardianDateline=source.id.startsWith('guardian-')?html.match(/<details\b[^>]*\bdata-gu-name=["']dateline["'][^>]*>[\s\S]*?<\/details>/i)?.[0]:null;
 const firstPublished=guardianDateline?.match(/First published on\s+([^<]+)/i)?.[1];
 const firstPublishedMinute=firstPublished?Date.parse(firstPublished.replace(/(\d{1,2})\.(\d{2})\b/,'$1:$2')):NaN;
 const original=[...new Set(dates.filter(date=>date&&(!firstPublished||Number.isFinite(firstPublishedMinute)&&Math.abs(Date.parse(date)-firstPublishedMinute)<60000)))];
 const norm=s=>plainText(s).toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
 const exactTitle=!!norm(candidate.headline)&&titles.some(title=>norm(title).includes(norm(candidate.headline)));
 const finalHeadlineMatched=exactTitle;
 const normalizedArticle=norm(text);
 const paragraphPattern=source.id==='reuters-tech'?/<div\b[^>]*\bdata-testid=["']paragraph-\d+["'][^>]*>([\s\S]*?)<\/div>/gi:/<p\b[^>]*>([\s\S]*?)<\/p>/gi;
 const firstParagraph=[...scope.matchAll(paragraphPattern)].map(m=>plainText(m[1])).find(p=>p.length>=100&&!/cookie|newsletter|subscribe|copyright|register|advertisement|sponsored|image credits/i.test(p)&&normalizedArticle.includes(norm(p)))||'';
 const untruncated=(candidate.feedSummary||'').replace(/\s*(?:\[\s*(?:…|\.{3})\s*\]|…|\.{3})\s*$/,'').trim();
 let sourceText=candidate.feedSummary?.length>=60&&normalizedArticle.includes(norm(candidate.feedSummary))?candidate.feedSummary:untruncated.length>=60&&normalizedArticle.includes(norm(untruncated))?untruncated:firstParagraph;
 let summarySupported=!!sourceText&&normalizedArticle.includes(norm(sourceText));
 // Some publishers give the feed a standfirst that the article page carries only in its own description metadata.
 // That is still the publisher's page for this exact article, so it can support the summary when the body does not.
 if(!summarySupported){
  const feedNorm=norm(untruncated||candidate.feedSummary||'');
  const described=metas.filter(m=>['description','og:description','twitter:description'].includes((m.property||m.name||'').toLowerCase())).map(m=>norm(m.content||'')).filter(d=>d.length>=60);
  if(feedNorm.length>=60&&described.some(d=>d.includes(feedNorm)||feedNorm.includes(d))){summarySupported=true;sourceText=untruncated||candidate.feedSummary;}
 }
 const feedTime=candidate.sourcePublishedAt;
 // Article publication metadata is authoritative. Feeds may round or update
 // timestamps; a bounded six-hour discrepancy can still be source-confirmed.
 let matchingDate=original.find(date=>!feedTime||Math.abs(Date.parse(date)-Date.parse(feedTime))<=6*3600000);
 // CNBC's feeds carry the last-modified time. The article's own original time stands when its
 // modified time is the feed's time, so an updated story keeps its true publication time.
 if(!matchingDate&&source.feedTimeIsModified&&feedTime&&original.length){
  const modified=[...html.matchAll(/["']dateModified["']\s*:\s*["']([^"']+)["']/gi)].map(m=>validTimestamp(m[1]));
  modified.push(...metas.filter(m=>['article:modified_time','datemodified','modifiedtime'].includes((m.property||m.name||'').toLowerCase())).map(m=>validTimestamp(m.content)));
  const earliest=[...original].sort()[0];
  if(modified.some(date=>date&&Math.abs(Date.parse(date)-Date.parse(feedTime))<=6*3600000)&&Date.parse(earliest)<=Date.parse(feedTime))matchingDate=earliest;
 }
 // Stripe's RSS rounds to midnight UTC; the article's original timestamp is
 // authoritative when it confirms that same publication day.
 if(!matchingDate&&source.id==='stripe'&&feedTime?.endsWith('T00:00:00.000Z'))matchingDate=original.find(date=>date.slice(0,10)===feedTime.slice(0,10));
 let articlePublishedDate=null,timeSource='article_metadata';
 if(!matchingDate&&!original.length&&feedTime&&['supabase','netlify-changelog'].includes(source.id)){
  const days=source.id==='supabase'?[...html.matchAll(/["']datePublished["']\s*:\s*["'](\d{4}-\d{2}-\d{2})["']/g)].map(match=>match[1]):metas.filter(m=>m.property==='article:published_time').map(m=>m.content);
  if(days.includes(feedTime.slice(0,10))){matchingDate=feedTime;articlePublishedDate=feedTime.slice(0,10);timeSource='official_feed_with_article_date';}
 }
 if(!matchingDate&&!original.length&&feedTime&&['fed','sec','raycast','sentry-changelog'].includes(source.id)){
  let rawDate;
  if(source.id==='fed')rawDate=html.match(/<p\b[^>]*class=["'][^"']*article__time[^"']*["'][^>]*>([^<]+)</i)?.[1];
  if(source.id==='sec')rawDate=html.match(/Washington[^<]{0,100}?,\s*([A-Z][a-z]{2,8}\.?\s+\d{1,2},\s+\d{4})/i)?.[1];
  // The release page gives the calendar date. Use the RSS timestamp only when that date agrees.
  if(source.id==='raycast')rawDate=article?.match(/<span\b[^>]*class=["'][^"']*_changelogDate\b[^"']*["'][^>]*>([A-Za-z]+ \d{1,2}, \d{4})<\/span>/i)?.[1];
  if(source.id==='sentry-changelog')rawDate=html.match(/<\/h1>\s*<div\b[^>]*>\s*<span\b[^>]*>\s*<time\b[^>]*\bdatetime=["']([A-Za-z]+ \d{1,2}, \d{4})["']/i)?.[1];
  const parsed=rawDate?Date.parse(plainText(rawDate)+' 12:00:00 GMT'):NaN;
  if(Number.isFinite(parsed)){articlePublishedDate=new Date(parsed).toISOString().slice(0,10);if(articlePublishedDate===feedTime.slice(0,10)){matchingDate=feedTime;timeSource='official_feed_with_article_date';}}
 }
 const reasons=[];
 if(!finalHeadlineMatched)reasons.push('article_headline_not_supported');
 if(!summarySupported)reasons.push('feed_summary_not_supported_by_article');
 if(!matchingDate&&!feedTime)reasons.push('original_publication_time_missing');
 if(!matchingDate)reasons.push(original.length?'article_and_feed_times_disagree':'article_publication_time_not_confirmed');
 const verified=finalHeadlineMatched&&summarySupported&&!!matchingDate;
 return {...candidate,tickers:extractNewsTickers(candidate.headline+' '+sourceText+' '+firstParagraph),sourceText,articleText:text,sourcePublishedAt:matchingDate||feedTime,evidence:{verified,checkedAt,feedUrl:source.feedUrl,feedPublishedAt:feedTime,articleUrl:candidate.sourceUrl,articlePublishedAt:timeSource==='article_metadata'?(matchingDate||original[0]||null):null,articlePublishedDate,timeSource,originalPublicationTimeConfirmed:!!matchingDate,headlineMatched:finalHeadlineMatched,summarySupported,timePrecision:matchingDate||feedTime?'second':'unknown',contentHash:createHash('sha256').update(text).digest('hex'),verificationReasons:reasons}};
}
// A publisher that moved its site keeps the same article paths. Stories stored under the old
// address count as known, so a move does not publish them a second time.
// GitHub moved github.blog to blog.github.com in December 2026.
const MOVED_HOSTS=new Map([['github.blog','blog.github.com']]);
export function knownUrlKey(value){
 try{
  const u=new URL(value);
  const host=MOVED_HOSTS.get(u.hostname)||u.hostname;
  if(host===u.hostname&&![...MOVED_HOSTS.values()].includes(host))return value;
  u.hostname=host;u.pathname=u.pathname.replace(/\/+$/,'')||'/';
  return u.href;
 }catch{return value;}
}
export async function collectCandidates({fetcher=fetch,now=Date.now(),knownUrls=[],maxPerSource=5,seen=null}={}){
 const known=new Set(knownUrls.flatMap(url=>[url,knownUrlKey(url)])),publisherUrls=new Set();
 const checkedAt=new Date(now).toISOString(),candidates=[],sources=[];
 // Bound article requests across all feeds as coverage grows. A slow publisher
 // cannot create hundreds of simultaneous requests or block other sources.
 let active=0;const waiting=[];
 const articleTask=async task=>{if(active>=12)await new Promise(resolve=>waiting.push(resolve));else active++;try{return await task();}finally{if(waiting.length)waiting.shift()();else active--;}};
 // Paused sources keep their trusted hosts (earlier stories stay valid) but are not fetched.
 // GlobeNewswire and Nasdaq fail at the feed. VentureBeat rate limits production.
 // MarketWatch's public Dow Jones feeds stopped updating (newest items are from 2025).
 // Barchart's feed is fine, but its article pages do not verify from production (headline, summary and time all unconfirmed).
 // PR Newswire and AlternativeTo reject article requests from production.
 const publishers=NEWS_SOURCES.filter(source=>!source.paused);
 const discoveryPublishers=publishers.filter(source=>source.category==='ai-tech'&&source.sourceType==='independent-reporting');
 const discoveryHosts=discoveryPublishers.flatMap(source=>source.hosts);
 const discoveryFeeds=Promise.all(DISCOVERY_FEEDS.map(async feed=>{
  const source={...feed,hosts:discoveryHosts};
  try{return {feed,links:parseFeed(await getText(feed.feedUrl,source,fetcher,150_000),source)};}
  catch{return {feed,links:null};}
 }));
 await Promise.all(publishers.filter(source=>source.feedUrl).map(async source=>{
  const status={id:source.id,name:source.name,status:'ok',checkedAt,feedUrl:source.feedUrl,found:0,verified:0,unverified:0,alreadyChecked:0,why:{}};
  const tally=result=>{for(const reason of result.evidence?.verificationReasons||[])status.why[reason]=(status.why[reason]||0)+1;};
  try{
   const entries=parseFeed(await getText(source.feedUrl,source,fetcher,source.feedLimit||LIMIT),source);status.found=entries.length;
   for(const candidate of entries)publisherUrls.add(candidate.sourceUrl);
   // The scheduled run checks a few items per publisher; the one-time starter
   // backfill can look farther into each feed without altering the source rules.
   const fresh=entries.filter(c=>!known.has(c.sourceUrl)&&!known.has(knownUrlKey(c.sourceUrl))&&(!c.sourcePublishedAt||(Date.parse(c.sourcePublishedAt)>=now-7*24*3600000&&Date.parse(c.sourcePublishedAt)<=now+300000)));
   // Stories an earlier run already judged are skipped, so each run reaches deeper into a busy feed instead of re-reading the same newest few.
   let checked=new Set();if(seen){try{checked=await seen(fresh.map(c=>c.sourceUrl));}catch{checked=new Set();}}
   status.alreadyChecked=fresh.filter(c=>checked.has(c.sourceUrl)).length;
   const current=fresh.filter(c=>!checked.has(c.sourceUrl)).slice(0,Math.max(1,Math.min(15,maxPerSource)));
   await Promise.all(current.map(c=>articleTask(async()=>{
    try{const result=verifyArticle(c,await getText(c.sourceUrl,source,fetcher,source.articleLimit),checkedAt);candidates.push(result);if(result.evidence.verified)status.verified++;else{status.unverified++;tally(result);}}
    catch(error){status.unverified++;{const why=/^(source_http_\d{3}|source_too_large|source_url_not_allowed|source_redirect_limit)$/.test(error.message||'')?error.message:/timeout|abort/i.test(error.name+' '+error.message)?'timeout':'network';const key='article_fetch_'+why;status.why[key]=(status.why[key]||0)+1;}candidates.push({...c,sourceText:c.feedSummary,evidence:{verified:false,checkedAt,feedUrl:source.feedUrl,timePrecision:c.sourcePublishedAt?'second':'unknown',verificationReasons:['article_could_not_be_verified']}});}
   })));
  }catch(error){status.status='failed';status.error=/^(source_http_\d{3}|source_too_large|source_url_not_allowed|xml_entities_not_allowed|invalid_feed)$/.test(error.message||'')?error.message:'source_fetch_failed';}
  sources.push(status);
 }));
 const discovery={},discovered=new Map();
 for(const {feed,links} of await discoveryFeeds){
  const status={status:links?'ok':'unavailable',matched:0,checked:0,verified:0};
  discovery[feed.id]=status;
  for(const link of links||[]){
   const url=new URL(link.sourceUrl);
   url.search='';
   const source=discoveryPublishers.find(publisher=>canonicalNewsUrl(url.href,publisher));
   if(!source||known.has(url.href)||publisherUrls.has(url.href)||discovered.has(url.href))continue;
   discovered.set(url.href,{source,feed,status});
   status.matched++;
  }
 }
 let checked=new Set();
 if(seen&&discovered.size){try{checked=await seen([...discovered.keys()]);}catch{/* Try the verified publisher page. */}}
 const selected=[...discovered].filter(([url])=>!checked.has(url)).slice(0,5);
 await Promise.all(selected.map(([sourceUrl,{source,feed,status}])=>articleTask(async()=>{
  status.checked++;
  try{
   const html=await getText(sourceUrl,source,fetcher,source.articleLimit);
   const metas=metadata(html);
   const headline=plainText(metas.find(meta=>meta.property==='og:title')?.content||tag(html,'h1')).slice(0,300);
   // Discovery feeds provide links. Display only information verified against the publisher page.
   const candidate=verifyArticle({sourceId:source.id,sourceName:source.name,sourceUrl,headline,category:source.category,sourceType:source.sourceType,sourcePublishedAt:null,feedSummary:''},html,checkedAt);
   if(!candidate.evidence.verified)return;
   const published=Date.parse(candidate.sourcePublishedAt);
   if(published>now||now-published>7*24*3600000)return;
   candidate.evidence.feedUrl=feed.feedUrl;
   candidates.push(candidate);
   status.verified++;
  }catch{/* A discovery link can fail while publisher feeds continue. */}
 })));
 return {candidates:candidates.sort((a,b)=>String(b.sourcePublishedAt||'').localeCompare(String(a.sourcePublishedAt||''))||Number(b.category==='indie-building')-Number(a.category==='indie-building')),sources:sources.sort((a,b)=>a.id.localeCompare(b.id)),discovery,checkedAt};
}

export const isTrustedNewsUrl=url=>NEWS_SOURCES.some(source=>!!canonicalNewsUrl(url,source));
