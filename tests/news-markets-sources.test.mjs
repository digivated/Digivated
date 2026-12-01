import test from 'node:test';
import assert from 'node:assert/strict';
import {collectCandidates,verifyArticle,parseFeed,canonicalNewsUrl,NEWS_SOURCES} from '../server/news-sources.mjs';
import {assessCandidate} from '../server/news-verification.mjs';

const src=id=>NEWS_SOURCES.find(s=>s.id===id);
const barchartUrl='https://www.barchart.com/story/news/9064417/stock-indices-settle-higher-on-tech-stock-strength';
const description='The S&amp;P 500 Index ($SPX ) (SPY ) closed up +0.65% on Monday, the Dow Jones Industrial Average ($DOWI ) (DIA ) closed up +0.10%, and the Nasdaq 100 Index ($IUXX ) (QQQ ) closed up +1.27%.  December E-mini S&amp;P futures (ESZ26 ) rose +0.67%, and December E-mini Nasdaq futures...';
const barchartFeed=`<rss><channel><item><guid isPermaLink="true">${barchartUrl}</guid><pubDate>Mon, 30 Nov 2026 21:37:15 +0000</pubDate><title>Stock Indices Settle Higher on Tech Stock Strength</title><description>${description}</description><link>${barchartUrl}</link><author>Rich Asplund</author></item></channel></rss>`;
const barchartPage=`<html><head><title>Stock Indices Settle Higher on Tech Stock Strength</title><meta property="og:title" content="Stock Indices Settle Higher on Tech Stock Strength"><meta name="description" content="${description.replace('December E-mini Nasdaq futures...','').trim()}..."><meta name="datePublished" content="2026-11-30T15:37:15-06:00"><meta name="dateModified" content="2026-11-30T15:37:15-06:00"></head><body><div>Stock Indices Settle Higher on Tech Stock Strength</div></body></html>`;

test('Barchart is an active Markets source with a strict story address',()=>{
 const barchart=src('barchart');
 assert.equal(barchart.category,'markets');
 assert.ok(!barchart.paused);
 assert.ok(canonicalNewsUrl(barchartUrl,barchart));
 assert.equal(canonicalNewsUrl('https://www.barchart.com/news/authors/19/Bill%20Baruch',barchart),'');
 assert.equal(canonicalNewsUrl('https://www.barchart.com/stocks/quotes/$SPX',barchart),'');
 assert.equal(canonicalNewsUrl('https://evil.example/story/news/1/a',barchart),'');
});

test('a Barchart story verifies against its own page and is published as Markets news',()=>{
 const [candidate]=parseFeed(barchartFeed,src('barchart'));
 assert.equal(candidate.sourcePublishedAt,'2026-11-30T21:37:15.000Z');
 const checked=verifyArticle(candidate,barchartPage,'2026-11-30T22:00:00.000Z');
 assert.equal(checked.evidence.verified,true,JSON.stringify(checked.evidence.verificationReasons));
 const result=assessCandidate(checked,{now:Date.parse('2026-11-30T22:00:00Z')});
 assert.equal(result.decision,'publish',JSON.stringify(result.reasons));
 assert.equal(result.category,'markets');
 // A page whose publication time disagrees with the feed is still refused.
 const wrong=verifyArticle(candidate,barchartPage.replaceAll('2026-11-30T15:37:15-06:00','2026-11-20T15:37:15-06:00'));
 assert.equal(wrong.evidence.verified,false);
});

test('Barchart promotional price-target pieces are not published',()=>{
 const [candidate]=parseFeed(barchartFeed.replace('Stock Indices Settle Higher on Tech Stock Strength','Analyst raises price target on Nvidia stock'),src('barchart'));
 const html=barchartPage.replaceAll('Stock Indices Settle Higher on Tech Stock Strength','Analyst raises price target on Nvidia stock');
 const result=assessCandidate(verifyArticle(candidate,html),{now:Date.parse('2026-11-30T22:00:00Z')});
 assert.notEqual(result.decision,'publish');
});

const cnbcUrl='https://www.cnbc.com/2026/11/18/jpmorgan-hyundai-card-ai-agents-payments.html';
const cnbcFeed=`<rss><channel><item><link>${cnbcUrl}</link><title>JPMorgan is working on AI agent transactions that don’t involve humans</title><description><![CDATA[JPMorgan and Hyundai Card are looking to expand the use of AI agents in financial transactions.]]></description><pubDate>Mon, 23 Nov 2026 06:06:55 GMT</pubDate></item></channel></rss>`;
const cnbcPage=`<html><head><meta property="og:title" content="JPMorgan is working on AI agent transactions that don’t involve humans"><meta name="description" content="JPMorgan and Hyundai Card are looking to expand the use of AI agents in financial transactions."><meta property="article:published_time" content="2026-11-17T23:30:13+0000"><meta property="article:modified_time" content="2026-11-23T06:06:55+0000"></head><body><h1>JPMorgan is working on AI agent transactions that don’t involve humans</h1></body></html>`;

test('a CNBC story the feed lists by its modified time keeps its original publication time',()=>{
 const [candidate]=parseFeed(cnbcFeed,src('cnbc-finance'));
 const checked=verifyArticle(candidate,cnbcPage);
 assert.equal(checked.evidence.verified,true,JSON.stringify(checked.evidence.verificationReasons));
 assert.equal(checked.sourcePublishedAt,'2026-11-17T23:30:13.000Z');
 assert.equal(checked.evidence.articlePublishedAt,'2026-11-17T23:30:13.000Z');
});

test('the modified-time allowance applies only when the article confirms the feed time',()=>{
 const [candidate]=parseFeed(cnbcFeed,src('cnbc-finance'));
 // The page does not say it was modified at the feed time: still a disagreement.
 const unrelated=cnbcPage.replace('2026-11-23T06:06:55+0000','2026-11-18T01:00:00+0000');
 const checked=verifyArticle(candidate,unrelated);
 assert.equal(checked.evidence.verified,false);
 assert.ok(checked.evidence.verificationReasons.includes('article_and_feed_times_disagree'));
 // A source that is not flagged keeps the strict six-hour rule.
 const npr='https://www.npr.org/2026/11/18/nx-s1-1/story';
 const [other]=parseFeed(cnbcFeed.replace(cnbcUrl,npr),src('npr-business'));
 assert.equal(other.sourcePublishedAt,'2026-11-23T06:06:55.000Z');
 assert.equal(verifyArticle(other,cnbcPage).evidence.verified,false);
});

test('an updated CNBC story older than a week is still outside the recency window',()=>{
 const [candidate]=parseFeed(cnbcFeed,src('cnbc-finance'));
 const checked=verifyArticle(candidate,cnbcPage);
 const result=assessCandidate(checked,{now:Date.parse('2026-11-30T12:00:00Z')});
 assert.equal(result.decision,'reject');
 assert.deepEqual(result.reasons,['story_outside_recency_window']);
});

test('MarketWatch stays trusted for earlier stories but is not fetched',async()=>{
 assert.ok(src('marketwatch').paused);
 assert.ok(canonicalNewsUrl('https://www.marketwatch.com/story/example-story-abc123',src('marketwatch')));
 const asked=[];
 const fetcher=async url=>{asked.push(url);return {ok:false,status:404,headers:{get:()=>null}};};
 await collectCandidates({fetcher,now:Date.parse('2026-11-30T22:00:00Z')});
 assert.ok(!asked.some(url=>url.includes('dowjones.io')));
 assert.ok(asked.some(url=>url.includes('barchart.com/news/rss/financials')));
});

test('Barchart is collected end to end alongside the other Markets feeds',async()=>{
 const fetcher=async url=>{
  if(url.includes('barchart.com/news/rss'))return {ok:true,status:200,headers:{get:()=>null},text:async()=>barchartFeed};
  if(url===barchartUrl)return {ok:true,status:200,headers:{get:()=>null},text:async()=>barchartPage};
  return {ok:false,status:404,headers:{get:()=>null}};
 };
 const result=await collectCandidates({fetcher,now:Date.parse('2026-11-30T22:00:00Z')});
 const mine=result.candidates.find(c=>c.sourceId==='barchart');
 assert.ok(mine&&mine.evidence.verified);
 assert.equal(result.sources.find(s=>s.id==='barchart').status,'ok');
});

test('NPR Business gets a longer article timeout and nothing else changes',()=>{
 assert.equal(src('npr-business').timeout,20000);
 assert.equal(NEWS_SOURCES.filter(s=>s.timeout).length,1);
});

test('CNBC Economy and Earnings are active Markets sources that share the CNBC rules',()=>{
 for(const id of ['cnbc-economy','cnbc-earnings']){
  const source=src(id);
  assert.equal(source.category,'markets');
  assert.ok(!source.paused);
  assert.ok(source.feedTimeIsModified);
  assert.ok(canonicalNewsUrl('https://www.cnbc.com/2026/11/30/india-gdp-q2-growth-economy.html',source));
  // Members-only Investing Club pages and video pages are not accepted.
  assert.equal(canonicalNewsUrl('https://www.cnbc.com/investingclub/2026/11/23/some-pick.html',source),'');
  assert.equal(canonicalNewsUrl('https://www.cnbc.com/video/2026/11/30/clip.html',source),'');
 }
 const [candidate]=parseFeed(cnbcFeed,src('cnbc-economy'));
 assert.equal(verifyArticle(candidate,cnbcPage).evidence.verified,true);
});

const vistry='https://www.theguardian.com/business/2026/nov/30/vistry-shares-housebuilder-cash-injection-ftse-250-loss';
const vistryFeed=`<rss><channel><item><title>Vistry shares plunge as housebuilder seeks £500m cash injection</title><link>${vistry}</link><description>&lt;p&gt;FTSE 250 firm, which is vital to Labour’s affordable homes programme, blames worsening market for bigger forecast loss&lt;/p&gt;</description><pubDate>Mon, 30 Nov 2026 12:33:17 GMT</pubDate></item></channel></rss>`;
const vistryPage=`<html><head><meta property="og:title" content="Vistry shares plunge as housebuilder seeks £500m cash injection"><meta name="description" content="FTSE 250 firm, which is vital to Labour’s affordable homes programme, blames worsening market for bigger forecast loss"><meta property="article:published_time" content="2026-11-30T12:33:17.000Z"></head><body><main><h1>Vistry shares plunge as housebuilder seeks £500m cash injection</h1></main></body></html>`;

test('Guardian stock markets stories verify and publish as Markets news; live blogs are not accepted',()=>{
 const source=src('guardian-markets');
 assert.equal(source.category,'markets');
 assert.ok(canonicalNewsUrl(vistry,source));
 assert.equal(canonicalNewsUrl('https://www.theguardian.com/business/live/2026/nov/30/stock-markets-worst-month',source),'');
 assert.equal(canonicalNewsUrl('https://www.theguardian.com/technology/2026/nov/29/anthropic-ipo',source),'');
 const [candidate]=parseFeed(vistryFeed,source);
 const checked=verifyArticle(candidate,vistryPage);
 assert.equal(checked.evidence.verified,true,JSON.stringify(checked.evidence.verificationReasons));
 const result=assessCandidate(checked,{now:Date.parse('2026-11-30T20:00:00Z')});
 assert.equal(result.decision,'publish',JSON.stringify(result.reasons));
 assert.equal(result.category,'markets');
 // The page's time must still agree with the feed.
 assert.equal(verifyArticle(candidate,vistryPage.replace('2026-11-30T12:33:17.000Z','2026-11-22T12:33:17.000Z')).evidence.verified,false);
});

test('every source id is unique and each active source points at its own allowed host',()=>{
 const ids=NEWS_SOURCES.map(s=>s.id);
 assert.equal(new Set(ids).size,ids.length);
 for(const source of NEWS_SOURCES.filter(s=>s.feedUrl))assert.ok(source.hosts.length>0&&source.feedUrl.startsWith('https://'),source.id);
 const activeMarkets=NEWS_SOURCES.filter(s=>s.category==='markets'&&!s.paused&&s.feedUrl).map(s=>s.id).sort();
 assert.deepEqual(activeMarkets,['barchart','cnbc-earnings','cnbc-economy','cnbc-finance','fed','guardian-markets','npr-business','sec']);
});
