import {accountSession} from './account-session.js';
import {projectFeedbackHref} from '../lib/project-links.mjs';
import {projectMarks} from '../lib/project-marks.mjs';
const status=document.getElementById('creator-public-status'),id=new URLSearchParams(location.search).get('id');
const safeUrl=value=>{try{const url=new URL(value);return ['https:','http:'].includes(url.protocol)?url.href:null;}catch{return null;}};
const actionStatus=document.getElementById('creator-action-status');
document.getElementById('creator-share').onclick=async()=>{try{await navigator.clipboard.writeText(location.href);actionStatus.textContent='Profile link copied.';}catch{actionStatus.textContent='Copy the address from your browser to share this profile.';}};
if(!id||!/^[a-f0-9-]{36}$/i.test(id))status.textContent='This profile could not be found.';
else (async()=>{
 const auth=await accountSession({optional:true}).catch(()=>null),headers=auth?.state==='signed-in'?{Authorization:`Bearer ${auth.session.access_token}`}:{},response=await fetch('/api/creator-profile?id='+encodeURIComponent(id),{headers,cache:'no-store'}),data=await response.json();
 if(!response.ok){if(response.status===404&&!document.querySelector('meta[name="robots"]')){const meta=document.createElement('meta');meta.name='robots';meta.content='noindex,follow';document.head.append(meta);}throw Error(data.error||'This profile could not be found.');}
 const {profile,projects=[],followers}=data;document.title=profile.name+' · Digivated';const summary=(profile.bio||`Projects and posts by ${profile.name} on Digivated.`).replace(/\s+/g,' ').slice(0,180);for(const selector of ['meta[name="description"]','meta[property="og:description"]','meta[name="twitter:description"]']){const node=document.querySelector(selector);if(node)node.setAttribute('content',summary);}for(const selector of ['meta[property="og:title"]','meta[name="twitter:title"]']){const node=document.querySelector(selector);if(node)node.setAttribute('content',profile.name+' · Digivated');}const canonical=document.querySelector('link[rel="canonical"]');if(canonical)canonical.href='https://digivated.com/creator?id='+encodeURIComponent(profile.id||id);document.getElementById('creator-title').textContent=profile.name;const avatar=document.getElementById('creator-avatar');avatar.textContent=profile.name.slice(0,1).toUpperCase();if(profile.logoUrl){const image=document.createElement('img');image.src=profile.logoUrl;image.alt='';avatar.replaceChildren(image);}document.getElementById('creator-bio').textContent=profile.bio||'Building and sharing on Digivated.';
 const recognition = document.getElementById('creator-reputation');
 if (profile.reputation) {
   const { emblem, status, label } = profile.reputation;
   recognition.textContent = `${emblem} ${status}${label ? ` · ${label}` : ''}`;
   recognition.hidden = false;
 }
 // Profile details: headline, location, joined date, extra links, skills, open to, building, stats.
 const text=(id,value)=>{const node=document.getElementById(id);if(!node)return;const target=node.querySelector('span')||node;target.textContent=value||'';node.hidden=!value;};
 text('creator-headline',profile.headline);
 text('creator-location',profile.location);
 const joined=Date.parse(profile.joinedAt);text('creator-joined',Number.isFinite(joined)?'Joined '+new Date(joined).toLocaleDateString('en-US',{month:'long',year:'numeric'}):'');
 const chipList=(id,items,labels={})=>{const box=document.getElementById(id);if(!box)return 0;box.replaceChildren(...items.map(item=>Object.assign(document.createElement('span'),{textContent:labels[item]||item})));return items.length;};
 const openLabels={feedback:'Feedback','beta-testers':'Beta testers',collaborators:'Collaborators',work:'New work'};
 const showCard=(id,on)=>{const card=document.getElementById(id);if(card)card.hidden=!on;return on;};
 const details=[showCard('creator-skills-card',chipList('creator-skills',Array.isArray(profile.skills)?profile.skills:[])>0),showCard('creator-opento-card',chipList('creator-opento',Array.isArray(profile.openTo)?profile.openTo:[],openLabels)>0),showCard('creator-building-card',!!profile.building)];
 if(profile.building)document.getElementById('creator-building').textContent=profile.building;
 const detailBox=document.getElementById('creator-details');if(detailBox)detailBox.hidden=!details.some(Boolean);
 const stat=(id,value)=>{const node=document.getElementById(id);if(node)node.textContent=new Intl.NumberFormat('en-US',{notation:'compact'}).format(Number(value)||0);};
 stat('creator-stat-projects',projects.length);stat('creator-stat-following',data.followingCount);
 for(const [field,value] of [['website',profile.website],['social',profile.social],['github',profile.github],['linkedin',profile.linkedin]]){const href=safeUrl(value);if(href){const link=document.getElementById('creator-'+field);link.href=href;link.hidden=false;}}
 const followerLabel=count=>new Intl.NumberFormat('en-US',{notation:'compact'}).format(Number(count)||0);document.getElementById('creator-followers').textContent=followerLabel(followers);
 const follow=document.getElementById('creator-follow');let following=!!data.following;
 if(!data.ownProfile){follow.hidden=false;follow.textContent=following?'Following':'Follow';follow.onclick=async()=>{if(auth?.state!=='signed-in'){location.href='/login?next='+encodeURIComponent(location.pathname+location.search);return;}follow.disabled=true;try{const result=await fetch('/api/creator-profile?action=follow',{method:'POST',headers:{...headers,'Content-Type':'application/json'},body:JSON.stringify({id,operation:following?'unfollow':'follow'})}),reply=await result.json();if(!result.ok)throw Error(reply.error||'Could not update follow.');following=reply.following;follow.textContent=following?'Following':'Follow';document.getElementById('creator-followers').textContent=followerLabel(reply.followers);actionStatus.textContent=following?'You’re following this creator.':'You stopped following this creator.';}catch(error){actionStatus.textContent=error.message;}finally{follow.disabled=false;}};}
 const postList=document.getElementById('creator-posts');
 let projectsShown = false;
 let postsStatus = 'Loading posts…';
 status.textContent = postsStatus;
 const projectTitle = document.getElementById('creator-projects-title');
 const list=document.getElementById('creator-projects');
 for(const project of projects){const article=document.createElement('article'),link=document.createElement('a'),title=document.createElement('h3'),description=document.createElement('p'),meta=document.createElement('span'),feedback=document.createElement('a');link.href=safeUrl(project.url)||'/discover';link.target='_blank';link.rel='noopener noreferrer';title.textContent=project.name;for(const key of projectMarks(project)){const badge=document.createElement('span');badge.className=key==='member'?'dg-badge dg-badge-member':'dg-badge';if(key==='member'){const mark=document.createElement('span');mark.className='dg-member-mark';mark.setAttribute('aria-hidden','true');badge.append(mark);}badge.append(key==='member'?'Pro':key==='spot'?'Spot':key==='fresh'?'New this week':'↗ Rising');title.append(badge);}description.textContent=project.description;meta.className='creator-activity-date';meta.textContent=project.date?new Date(project.date).toLocaleDateString(undefined,{year:'numeric',month:'short',day:'numeric'}):'Published project';link.append(meta,title,description);feedback.className='creator-feedback-link';feedback.href=projectFeedbackHref(project.id,project.pageUrl);feedback.textContent='Give feedback →';article.append(link,feedback);list.append(article);}
 const tabs = [...document.querySelectorAll('[data-profile-tab]')];
 for (const tab of tabs) {
   tab.addEventListener('click', () => {
     projectsShown = tab.dataset.profileTab === 'projects';
     for (const item of tabs) {
       item.classList.toggle('active', item === tab);
       item.setAttribute('aria-pressed', String(item === tab));
     }
     postList.hidden = projectsShown;
     list.hidden = !projectsShown;
     projectTitle.hidden = !projectsShown || !projects.length;
     status.textContent = projectsShown
       ? (projects.length ? `${projects.length} published projects` : 'No published projects yet.')
       : postsStatus;
   });
   tab.disabled = false;
 }

 try{const postResponse=await fetch('/api/creator-profile?action=posts&author='+encodeURIComponent(id),{headers,cache:'no-store'}),postData=await postResponse.json();if(!postResponse.ok)throw Error('Posts are temporarily unavailable.');
 postsStatus=postData.posts.length?`${postData.posts.length} recent posts`:'No posts yet.';{const node=document.getElementById('creator-stat-posts');if(node)node.textContent=String(postData.posts.length);}for(const post of postData.posts){const article=document.createElement('article'),heading=document.createElement('strong'),time=document.createElement('time'),body=document.createElement('p');article.className='creator-post';article.id='post-'+post.id;heading.textContent=profile.name;time.dateTime=post.createdAt;time.textContent=new Date(post.createdAt).toLocaleDateString();body.textContent=post.body;article.append(heading,time,body);if(post.media?.url){const media=post.media.type.startsWith('video/')?document.createElement('video'):document.createElement('img');media.src=post.media.url;media.className='creator-post-media';if(media.tagName==='VIDEO'){media.controls=true;media.preload='none';media.playsInline=true;}else{media.alt='Media shared with this post';media.loading='lazy';}article.append(media);}
 const actions=document.createElement('div');actions.className='creator-post-actions';
 for(const kind of ['like','save']){const button=document.createElement('button');button.type='button';let active=!!post[kind==='like'?'liked':'saved'];const label=()=>kind==='like'?`${active?'Liked':'Like'}${post.likes?' · '+post.likes:''}`:active?'Saved':'Save';button.textContent=label();button.classList.toggle('active',active);button.setAttribute('aria-pressed',String(active));button.onclick=async()=>{if(auth?.state!=='signed-in'){location.href='/login?next='+encodeURIComponent(location.pathname+location.search);return;}button.disabled=true;try{const response=await fetch('/api/creator-profile?action=react',{method:'POST',headers:{...headers,'Content-Type':'application/json'},body:JSON.stringify({id:post.id,kind})}),result=await response.json();if(!response.ok)throw Error(result.error||'Could not update this post.');active=!!result.active;if(kind==='like')post.likes=result.likes;button.textContent=label();button.classList.toggle('active',active);button.setAttribute('aria-pressed',String(active));}catch(error){actionStatus.textContent=error.message;}finally{button.disabled=false;}};actions.append(button);}
 const share=document.createElement('button');share.type='button';share.textContent='Share';share.onclick=async()=>{const url=new URL(location.href);url.hash=article.id;try{await navigator.clipboard.writeText(url.href);actionStatus.textContent='Post link copied.';}catch{actionStatus.textContent='Copy this link: '+url.href;}};actions.append(share);
 // Your own profile: a Delete button that asks once more before removing the post.
 if(data.ownProfile){const remove=document.createElement('button');remove.type='button';remove.className='creator-post-delete';remove.textContent='Delete';let armed=null;remove.onclick=async()=>{if(!armed){remove.textContent='Tap again to delete';remove.classList.add('is-armed');armed=setTimeout(()=>{armed=null;remove.textContent='Delete';remove.classList.remove('is-armed');},4000);return;}clearTimeout(armed);armed=null;remove.disabled=true;remove.textContent='Deleting…';try{const result=await fetch('/api/creator-profile?action=delete-post',{method:'POST',headers:{...headers,'Content-Type':'application/json'},body:JSON.stringify({id:post.id})}),reply=await result.json().catch(()=>({}));if(!result.ok)throw Error(reply.error||'This post could not be deleted.');article.remove();const left=postList.querySelectorAll('.creator-post').length;postsStatus=left?`${left} recent posts`:'No posts yet.';status.textContent=postsStatus;const count=document.getElementById('creator-stat-posts');if(count)count.textContent=String(left);actionStatus.textContent='Post deleted.';}catch(error){remove.disabled=false;remove.textContent='Delete';remove.classList.remove('is-armed');actionStatus.textContent=error.message;}};actions.append(remove);}
 article.append(actions);postList.append(article);}}catch{postsStatus='Posts are temporarily unavailable.';}
 if (!projectsShown) {
   status.textContent = postsStatus;
   if (location.hash.startsWith('#post-')) document.getElementById(location.hash.slice(1))?.scrollIntoView();
 }

})().catch(error=>{status.textContent=error.message;});
