import test from 'node:test';import assert from 'node:assert';
import {autoFollowDigivated,syncAutoFollows,DIGIVATED_ACCOUNT_ID} from '../server/auto-follow.mjs';
// tiny fake redis running the Lua logic by hand
function fake(){const sets=new Map(),kv=new Map([[`digivated:creator:profile:${DIGIVATED_ACCOUNT_ID}`,'{}']]);const S=k=>{if(!sets.has(k))sets.set(k,new Set());return sets.get(k)};
 return {sets,redis:async c=>{if(c[0]==='SMISMEMBER')return c.slice(2).map(i=>S(c[1]).has(i)?1:0);
  if(c[0]==='EVAL'){const [,, ,done,fol,fing,prof,id,dg]=c;if(S(done).has(id))return 0;S(done).add(id);if(!kv.has(prof)){S(done).delete(id);return 0}S(fol).add(id);S(fing).add(dg);return 1}}}}
const A='11111111-1111-4111-8111-111111111111',B='22222222-2222-4222-8222-222222222222';
test('follows once, respects unfollow, skips self',async()=>{const f=fake();
 assert.equal(await autoFollowDigivated(f.redis,A),true);assert.equal(await autoFollowDigivated(f.redis,A),false);
 assert.equal(await autoFollowDigivated(f.redis,DIGIVATED_ACCOUNT_ID),false);
 f.sets.get(`digivated:creator:followers:${DIGIVATED_ACCOUNT_ID}`).delete(A);
 assert.equal(await autoFollowDigivated(f.redis,A),false);
 const client={auth:{admin:{listUsers:async()=>({data:{users:[{id:A},{id:B},{id:DIGIVATED_ACCOUNT_ID}]}})}}};
 assert.deepEqual(await syncAutoFollows({},f.redis,client),{followed:1});
 assert.ok(f.sets.get(`digivated:creator:followers:${DIGIVATED_ACCOUNT_ID}`).has(B));});
