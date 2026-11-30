import test from 'node:test';
import assert from 'node:assert/strict';
import {makeCreatorProfileHandler} from '../server/creator-profile.mjs';
import {readRoles} from '../server/member-role.mjs';

const alice='123e4567-e89b-42d3-a456-426614174000',bob='123e4567-e89b-42d3-a456-426614174001';
function fixture(options={}){
 const values=new Map(),sets=new Map(),members=new Map();
 const redis=async([command,...args])=>{
  if(command==='GET')return values.get(args[0])??null;
  if(command==='SET'){values.set(args[0],args[1]);return 'OK';}
  if(command==='DEL'){values.delete(args[0]);return 1;}
  if(command==='INCR'){const n=Number(values.get(args[0])||0)+1;values.set(args[0],n);return n;}
  if(command==='ZADD'){const items=sets.get(args[0])||[];items.unshift(args[2]);sets.set(args[0],items);return 1;}
  if(command==='ZREM')return 1;
  if(command==='ZREVRANGE')return(sets.get(args[0])||[]).slice(Number(args[1]),Number(args[2])+1);
  if(command==='MGET')return args.map(key=>values.get(key)||null);
  if(command==='SCARD')return (members.get(args[0])||new Set()).size;
  if(command==='SMEMBERS')return [...(members.get(args[0])||new Set())];
  if(command==='SISMEMBER')return (members.get(args[0])||new Set()).has(args[1])?1:0;
  if(command==='EVAL'&&args[1]===1){const key=args[2];const n=Number(values.get(key)||0)+1;values.set(key,n);return n;}
  if(command==='EVAL'&&args[1]===2){const [,count,postKey,setKey,member]=args;if(!values.has(postKey))return -1;const group=members.get(setKey)||new Set();if(group.has(member))group.delete(member);else group.add(member);members.set(setKey,group);return group.size;}
  if(command==='EVAL'){const [,count,wait,daily,duplicate]=args;assert.equal(count,3);if(values.has(wait))return 1;const n=Number(values.get(daily)||0)+1;values.set(daily,n);if(n>30)return 2;if(values.has(duplicate))return 3;values.set(wait,'1');values.set(duplicate,'1');return 0;}
  throw Error(command);
 };
 const handler=makeCreatorProfileHandler({redis,env:options.env||{},storageClient:options.storageClient,verifyAccount:async req=>req.headers.authorization?{id:req.headers.authorization==='Alice'?alice:bob}:null});
 const call=async(method,url,body,actor)=>{let raw;const res={setHeader(){},end(value){raw=value;}};await handler({method,url,body,headers:{origin:'https://digivated.com','content-type':'application/json',...(actor?{authorization:actor}:{})}},res);return{status:res.statusCode,...JSON.parse(raw)};};
 return{call,values,sets,members};
}
test('Members pick Maker or Browser, and only those two values are kept',async()=>{
 const {call,values}=fixture();
 values.set('digivated:creator:profile:'+alice,JSON.stringify({name:'Alice',public:true}));
 assert.equal((await call('POST','/?action=role',{role:'browser'})).status,401);
 assert.equal((await call('POST','/?action=role',{role:'admin'},'Alice')).status,400);
 assert.equal((await call('GET','/',null,'Alice')).role,null);
 const saved=await call('POST','/?action=role',{role:'browser'},'Alice');
 assert.equal(saved.status,200);assert.equal(saved.role,'browser');
 assert.equal(values.get('digivated:creator:role:'+alice),'browser');
 assert.equal((await call('GET','/',null,'Alice')).role,'browser');
 assert.equal((await call('GET','/?id='+alice)).profile.role,'browser');
 await call('POST','/?action=role',{role:'maker'},'Alice');
 assert.equal((await call('GET','/?id='+alice)).profile.role,'maker');
});

test('Accounts that never chose are shown as Makers',async()=>{
 const values=new Map([['digivated:creator:role:'+bob,'browser']]);
 const roles=await readRoles(async([command,...keys])=>{assert.equal(command,'MGET');return keys.map(key=>values.get(key)??null);},[alice,bob,'not-an-id']);
 assert.deepEqual([...roles],[[alice,'maker'],[bob,'browser']]);
 assert.equal((await readRoles(async()=>{throw Error('down');},[alice])).get(alice),'maker');
});

test('Connections list public followers with roles and the viewer follow state',async()=>{
 const {call,values,members}=fixture();
 const carol='123e4567-e89b-42d3-a456-426614174002',hidden='123e4567-e89b-42d3-a456-426614174003';
 values.set('digivated:creator:profile:'+alice,JSON.stringify({name:'Alice',public:true}));
 values.set('digivated:creator:profile:'+bob,JSON.stringify({name:'Bob',headline:'Maker of things',public:true}));
 values.set('digivated:creator:profile:'+carol,JSON.stringify({name:'Carol',public:true}));
 values.set('digivated:creator:profile:'+hidden,JSON.stringify({name:'Hidden',public:false}));
 values.set('digivated:creator:role:'+carol,'browser');
 members.set('digivated:creator:followers:'+alice,new Set([carol,bob,hidden]));
 members.set('digivated:creator:following:'+bob,new Set([carol]));
 assert.equal((await call('GET','/?action=connections&id='+alice+'&type=friends')).status,400);
 const list=await call('GET','/?action=connections&id='+alice+'&type=followers',null,'Bob');
 assert.equal(list.status,200);assert.equal(list.total,3);
 assert.deepEqual(list.people.map(p=>[p.name,p.role,p.following,p.self]),[['Bob','maker',false,true],['Carol','browser',true,false]]);
 assert.equal((await call('GET','/?action=connections&id='+hidden+'&type=followers')).status,404);
});

test('Follow status tells a signed-in viewer which of these authors they follow',async()=>{
 const {call,members}=fixture();
 const carol='123e4567-e89b-42d3-a456-426614174002';
 members.set('digivated:creator:following:'+alice,new Set([bob]));
 assert.equal((await call('GET','/?action=follow-status&ids='+bob)).status,401);
 const result=await call('GET',`/?action=follow-status&ids=${bob},${carol},not-an-id,${bob}`,null,'Alice');
 assert.equal(result.status,200);assert.deepEqual(result.following,[bob]);
 assert.deepEqual((await call('GET','/?action=follow-status',null,'Alice')).following,[]);
});
