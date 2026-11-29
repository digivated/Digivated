import { rankingPeriodStarts } from '../src/lib/launch-calendar.mjs';
import { createHmac, randomUUID } from 'node:crypto';
import resources from '../src/data/resources.json' with { type: 'json' };
import { redisClient } from './submissions.mjs';
import { validId, storageKey, projectPublic, contentPublic } from './admin-store.mjs';
import { addNotification, notifyUpvoteDigest } from './notifications.mjs';
import { verifiedAccount } from './project-account.mjs';
import { bumpStat, forgetVoteWeight, isFresh, recordVoteWeight } from './launch-score.mjs';

const builtinResources = new Set(['builtin-ui-ux-prompt-packet', ...resources.filter(item => item.status === 'published').map(item => item.slug)]);
const itemKey = (type,id) => `${type}:${id}`;
const likeKey = (type,id) => `digivated:card:likes:${itemKey(type,id)}`;
export const commentIndex = (type,id) => `digivated:card:comments:${itemKey(type,id)}`;
export const commentKey = id => `digivated:card:comment:${id}`;
const LIKE = `
local liked = redis.call('GET', KEYS[1])
local count = tonumber(redis.call('GET', KEYS[2]) or '0')
if ARGV[1]=='like' then
  if liked then
    redis.call('PERSIST', KEYS[1])
  else
    redis.call('SET', KEYS[1], '1')
    redis.call('ZADD', KEYS[3], ARGV[2], ARGV[3])
    count = redis.call('INCR', KEYS[2])
  end
elseif ARGV[1]=='unlike' and liked then
  redis.call('DEL', KEYS[1])
  redis.call('ZREM', KEYS[3], ARGV[3])
  if count > 0 then count = redis.call('DECR', KEYS[2]) end
end
local result = {count, ARGV[1]=='like' and 1 or 0}
for i = 4, #ARGV do
  result[#result + 1] = redis.call('ZCOUNT', KEYS[3], ARGV[i], ARGV[2])
end
return result`;
export const COMMENT = `local n=redis.call('INCR',KEYS[1]); if n==1 then redis.call('EXPIRE',KEYS[1],86400) end; if n>3 then return 0 end; redis.call('SET',KEYS[2],ARGV[1]); redis.call('ZADD',KEYS[3],ARGV[2],ARGV[3]); if ARGV[4]=='approved' then redis.call('ZADD',KEYS[4],ARGV[2],ARGV[3]) end; return 1`;
const MODERATE = `local raw=redis.call('GET',KEYS[1]); if not raw then return -1 end; local entry=cjson.decode(raw); if entry.status~='pending' and not (entry.status=='approved' and entry.purpose=='project-feedback' and ARGV[1]=='rejected') then return 0 end; if ARGV[1]=='approved' and entry.purpose=='packet-feedback' and entry.quoteConsent~=true then return -3 end; entry.status=ARGV[1]; redis.call('SET',KEYS[1],cjson.encode(entry)); if ARGV[1]=='approved' then redis.call('ZADD',KEYS[2],ARGV[2],entry.id) else redis.call('ZREM',KEYS[2],entry.id) end; return 1`;

export async function isPublicItem(redis,type,id) {
  if (type === 'resource' && builtinResources.has(id)) return true;
  if (type === 'thread') { if(!validId(id))return false; try { return JSON.parse(await redis(['GET',`digivated:thread:${id}`]))?.status === 'published'; } catch { return false; } }
  const kind=type === 'project' ? 'submission' : 'resource';
  const raw=await redis(['GET',storageKey(kind,id)]);
  const record=raw ? JSON.parse(raw) : null;
  return !!(record && (type === 'project' ? projectPublic(record) : contentPublic('resource',record)));
}
export async function listComments(redis,type,id) {
  const ids=await redis(['ZREVRANGE',commentIndex(type,id),0,29]);
  const raws=ids.length ? await redis(['MGET',...ids.map(commentKey)]) : [];
  return raws.filter(Boolean).map(raw=>JSON.parse(raw)).filter(entry=>entry.status==='approved' && (entry.purpose!=='packet-feedback' || entry.quoteConsent===true)).map(({name,body,date,purpose,quoteConsent})=>({name,body,date,...(purpose==='packet-feedback' && quoteConsent===true ? {quote:true} : {})}));
}
export async function listPendingComments(redis,offset=0) {
  const ids=await redis(['ZREVRANGE','digivated:card:comments:all',offset,offset+49]);
  const raws=ids.length ? await redis(['MGET',...ids.map(commentKey)]) : [];
  return {items:raws.filter(Boolean).map(raw=>JSON.parse(raw)).map(({id,type,itemId,name,body,date,status,purpose,quoteConsent,visitReview,maker})=>({id,type,itemId,name,body,date,status,...(visitReview && !maker ? { visitReview: true } : {}),...(purpose==='packet-feedback'?{purpose,quoteConsent:quoteConsent===true}:purpose==='project-feedback'?{purpose}:{})})),next:ids.length===50?offset+50:null};
}
// Keep the moderation record and remove only the public index entry. Older
// guest project posts lack the account and profile fields used by member posts.
const LEGACY_GUEST_BATCH = `
local ids = redis.call('ZRANGE', KEYS[1], ARGV[1], tonumber(ARGV[1]) + 99)
local count = 0
for _, id in ipairs(ids) do
  local key = 'digivated:card:comment:' .. id
  local raw = redis.call('GET', key)
  if raw then
    local ok, entry = pcall(cjson.decode, raw)
    if ok and type(entry) == 'table' and entry.id == id and entry.type == 'project'
      and (entry.purpose == 'project-feedback' or entry.purpose == nil)
      and type(entry.itemId) == 'string' and not entry.accountId
      and entry.avatar == nil and entry.profileUrl == nil
      and (entry.status == 'approved' or entry.status == 'pending') then
      count = count + 1
      if ARGV[2] == '1' then
        entry.status = 'removed'
        entry.removedAt = ARGV[3]
        entry.legacyGuestRemoved = true
        redis.call('SET', key, cjson.encode(entry))
        redis.call('ZREM', 'digivated:card:comments:project:' .. entry.itemId, id)
      end
    end
  end
end
return {count, #ids}
`;

export async function legacyGuestCommentBatch(redis, offset, apply, now = new Date()) {
  const [count, scanned] = await redis(['EVAL', LEGACY_GUEST_BATCH, 1,
    'digivated:card:comments:all', offset, apply ? '1' : '0', now.toISOString()]);
  return { count, next: scanned === 100 ? offset + scanned : null };
}

export async function moderateComment(redis,id,status) {
  if(!validId(id)||!['approved','rejected'].includes(status))return 0;
  const raw=await redis(['GET',commentKey(id)]);
  if(!raw)return -1;
  const entry=JSON.parse(raw);
  if(status==='approved' && entry.purpose==='packet-feedback' && entry.quoteConsent!==true)return -3;
  if(!await isPublicItem(redis,entry.type,entry.itemId) && status==='approved')return -2;
  return redis(['EVAL',MODERATE,2,commentKey(id),commentIndex(entry.type,entry.itemId),status,Date.parse(entry.date)]);
}

export function makeCardInteractionHandler(deps={}) {
  return async(req,res)=>{
    res.setHeader('Content-Type','application/json; charset=utf-8');res.setHeader('Cache-Control','no-store');res.setHeader('X-Content-Type-Options','nosniff');
    const send=(status,body)=>{res.statusCode=status;res.end(JSON.stringify(body));};
    try {
      if(!['GET','POST'].includes(req.method)){res.setHeader('Allow','GET, POST');return send(405,{error:'Method not allowed.'});}
      const env=deps.env||process.env;
      const origin=env.SUBMISSIONS_ORIGIN||'https://digivated.com';
      if(req.method==='POST'&&(req.headers.origin!==origin||req.headers['sec-fetch-site']==='cross-site'))return send(403,{error:'Open this on Digivated to continue.'});
      const url=new URL(req.url,'https://digivated.invalid');
      if(url.pathname!=='/api/card-interactions')return send(404,{error:'Not found.'});
      let body={};
      if(req.method==='POST'){
        if(!/^application\/json(?:;|$)/i.test(req.headers['content-type']||''))return send(415,{error:'Use the form on Digivated.'});
        if(Number(req.headers['content-length']||0)>2048)return send(413,{error:'This comment is too long.'});
        body=req.body;
        if(body===undefined){const chunks=[];let size=0;for await(const chunk of req){size+=Buffer.byteLength(chunk);if(size>2048)return send(413,{error:'This comment is too long.'});chunks.push(Buffer.from(chunk));}body=Buffer.concat(chunks).toString('utf8');}
        if(Buffer.isBuffer(body))body=body.toString('utf8');
        if(typeof body==='string')try{body=JSON.parse(body);}catch{return send(400,{error:'Check the form and try again.'});}
        if(!body||typeof body!=='object'||Array.isArray(body)||Buffer.byteLength(JSON.stringify(body))>2048)return send(400,{error:'Check the form and try again.'});
      }
      if(body.action==='upvote')body.action='like';
      if(body.action==='remove-upvote')body.action='unlike';
      const type=req.method==='GET'?url.searchParams.get('type'):body.type;
      const id=req.method==='GET'?url.searchParams.get('id'):body.id;
      if(!['project','resource'].includes(type)||!validId(id))return send(404,{error:'This item is not available.'});
      if(!deps.redis&&(!env.SUBMISSIONS_REDIS_REST_URL||!env.SUBMISSIONS_REDIS_REST_TOKEN))return send(503,{error:'Comments are temporarily unavailable.'});
      const redis=deps.redis||redisClient(env);
      if(!await isPublicItem(redis,type,id))return send(404,{error:'This item is not available.'});
      if(req.method==='GET'){
        const [likes,comments,count,fresh]=await Promise.all([redis(['GET',likeKey(type,id)]),listComments(redis,type,id),redis(['ZCARD',commentIndex(type,id)]),type==='project'?isFresh(redis,id):false]);
        // Fair start: this week's counts stay hidden until Tuesday at 9:00 AM Eastern.
        return send(200,{likes:fresh?null:Number(likes||0),...(fresh?{fresh:true}:{}),comments,commentCount:Number(count||0)});
      }
      const ip=req.headers['x-real-ip'];
      if(!deps.redis&&(env.VERCEL!=='1'||typeof ip!=='string'||!ip))return send(503,{error:'This action is temporarily unavailable.'});
      if(/bot|crawler|spider|headless|preview/i.test(req.headers['user-agent']||''))return send(403,{error:'This action is unavailable.'});
      const visitor=createHmac('sha256',env.SUBMISSIONS_REDIS_REST_TOKEN||'test-only').update(`${type}:${id}:${ip||'fixture'}`).digest('hex');
      if(body.action==='like'||body.action==='unlike'){
        const now = Date.now();
        const wasLiked = type==='project' ? await redis(['GET', `digivated:card:liked:${visitor}`]) : '1';
        // Signed-in upvotes weigh more in the launch score (see launch-score.mjs).
        let account=null;
        if(type==='project'&&req.headers.authorization){try{account=await (deps.verifyAccount||verifiedAccount)(req,env,deps.fetcher||fetch);}catch{account=null;}}
        const includePeriods = type === 'project' && body.includePeriods === true;
        const [likes, liked, daily, weekly, monthly] = await redis(['EVAL', LIKE, 3,
          `digivated:card:liked:${visitor}`, likeKey(type,id), `digivated:card:votes:${type}:${id}`,
          body.action, now, visitor, ...(includePeriods ? rankingPeriodStarts(now) : [])]);
        if(type==='project'&&body.action==='like'&&!wasLiked&&Number(liked)===1){try{await recordVoteWeight(redis,{id,visitor,account,now});await bumpStat(redis,id,'upvotes',now);}catch{}}
        if(type==='project'&&body.action==='unlike'&&wasLiked&&Number(liked)===0){try{await forgetVoteWeight(redis,{id,visitor,account});}catch{}}
        const fresh=type==='project'&&await isFresh(redis,id,now);
        if(body.action==='like'&&type==='project'&&!wasLiked && Number(liked)===1){
          // Makers get one upvote digest per project per day.
          try{const record=JSON.parse(await redis(['GET',storageKey('submission',id)]));const project=record&&projectPublic(record);if(project&&record.accountId)await notifyUpvoteDigest(redis,{recipientId:record.accountId,subjectKey:`project:${id}`,subject:project.name,link:project.pageUrl,noun:'project'});}catch{}
        }
        if(fresh)return send(200,{liked:Boolean(Number(liked)),likes:null,fresh:true,...(includePeriods?{votes:{all:null,daily:null,weekly:null,monthly:null}}:{})});
        return send(200, {liked: Boolean(Number(liked)), likes: Number(likes),
          ...(includePeriods ? {votes: {all: Number(likes), daily: Number(daily), weekly: Number(weekly), monthly: Number(monthly)}} : {})});
      }
      const isFeedback=body.action==='feedback';
      const isProjectFeedback=body.action==='project-feedback';
      if(body.action!=='comment'&&!isFeedback&&!isProjectFeedback)return send(400,{error:'Unknown action.'});
      if(isProjectFeedback&&type!=='project')return send(400,{error:'Choose a project to give feedback.'});
      // Project discussions need an account (see /api/discussions), so replies can be notified.
      if(isProjectFeedback)return send(401,{error:'Sign in on the project page to join the discussion.'});
      if(isFeedback && (type!=='resource'||id!=='builtin-ui-ux-prompt-packet'))return send(400,{error:'Use the packet feedback form.'});
      if(isFeedback && typeof body.quoteConsent!=='boolean')return send(400,{error:'Choose whether your feedback may be quoted.'});
      if(body.company)return send(400,{error:'Check the form and try again.'});
      const name=typeof body.name==='string'?body.name.trim():'',comment=typeof body.comment==='string'?body.comment.trim():'';
      if(name.length>40||comment.length<4||comment.length>500)return send(400,{error:`Use up to 40 characters for your name and 4 to 500 for your ${isProjectFeedback?'feedback':'comment'}.`});
      const entry={id:randomUUID(),type,itemId:id,name:name||(isFeedback?'Anonymous tester':'Guest'),body:comment,date:new Date().toISOString(),status:isProjectFeedback?'approved':'pending',...(isFeedback?{purpose:'packet-feedback',quoteConsent:body.quoteConsent}:isProjectFeedback?{purpose:'project-feedback'}:{})};
      const saved=await redis(['EVAL',COMMENT,4,`digivated:card:comment-limit:${visitor}`,commentKey(entry.id),'digivated:card:comments:all',commentIndex(type,id),JSON.stringify(entry),Date.parse(entry.date),entry.id,entry.status]);
      if(saved!==1){res.setHeader('Retry-After','86400');return send(429,{error:`You’ve reached today’s ${isProjectFeedback?'feedback':'comment'} limit. Please try again tomorrow.`});}
      if(isProjectFeedback){try{const raw=await redis(['GET',storageKey('submission',id)]);const owner=raw&&JSON.parse(raw).accountId;if(owner)await addNotification(redis,{recipientId:owner,type:'feedback',targetId:id});}catch{}}
      return send(201,{ok:true,message:isFeedback ? body.quoteConsent ? 'Thanks. Your feedback is saved for review. You have allowed a public quote; nothing is published automatically.' : 'Thanks. Your feedback is saved privately for review and will not be published.' : isProjectFeedback?'Thanks for sharing your feedback. It is now visible on this project.':'Thanks for sharing your thoughts. Your comment will appear after review.'});
    }catch{return send(503,{error:'This action is temporarily unavailable. Please try again later.'});}
  };
}
