import { mountDiscussion } from './discussion.js';
import { followButton } from './follow-controls.js';
import { projectLogo, resolveProjectLogo } from './project-logo.js';

const comments = document.querySelector('[data-project-comments]');
// The server renders a placeholder; the discussion replaces it once scripts run.
if (comments) {
  const id = comments.dataset.projectComments;
  const discussion = mountDiscussion(comments, { type: 'project', id });
  document.addEventListener('digivated:project-feedback-posted', event => {
    if (event.detail?.id === id) discussion.reload({ keepComposer: true }).catch(() => {});
  });
}
const status = document.querySelector('[data-share-status]');
const url = location.origin + location.pathname;
document.querySelector('[data-copy-link]')?.addEventListener('click',async()=>{
  try { await navigator.clipboard.writeText(url); status.textContent='Link copied.'; }
  catch { status.replaceChildren(document.createTextNode('Copy this link: '));const input=document.createElement('input');input.value=url;input.readOnly=true;input.setAttribute('aria-label','Project link');status.append(input);input.focus();input.select(); }
});
const share=document.querySelector('[data-native-share]');
if(share && navigator.share){share.hidden=false;share.addEventListener('click',async()=>{try{await navigator.share({title:document.title,url});status.textContent='';}catch(error){if(error.name!=='AbortError')status.textContent='Sharing is unavailable. Use Copy link instead.';}});}
const cover = document.querySelector('.launch-cover img');
if (cover) {
  if (cover.complete && !cover.naturalWidth) cover.remove();
  else cover.addEventListener('error', () => cover.remove(), { once: true });
}

for (const image of document.querySelectorAll('.launch-shot img')) {
  const showUnavailable = () => {
    const note = document.createElement('p');
    note.className = 'launch-shot-unavailable';
    note.textContent = 'Screenshot currently unavailable.';
    image.replaceWith(note);
  };
  if (image.complete && !image.naturalWidth) showUnavailable();
  else image.addEventListener('error', showUnavailable, { once: true });
}

const identity = document.querySelector('.launch-identity');
if (identity) resolveProjectLogo(identity);

const relatedPanel = document.querySelector('[data-launch-related]');
function loadRelatedProjects() {
  const { launchRelated: currentId, category } = relatedPanel.dataset;
  fetch('/api/projects', { signal: AbortSignal.timeout(8000) })
    .then(response => response.ok ? response.json() : null)
    .then(data => {
      if (!Array.isArray(data?.items)) return;
      const projects = data.items.filter(project => project.id !== currentId && project.category === category
        && /^\/projects\/(?:listing\/)?[a-z0-9][a-z0-9-]*$/.test(project.pageUrl || '')).slice(0, 4);
      if (!projects.length) return;
      const list = relatedPanel.querySelector('ul');
      for (const project of projects) {
        const row = document.createElement('li');
        const link = document.createElement('a');
        link.href = project.pageUrl;
        link.setAttribute('aria-label', project.name);
        const art = projectLogo(project, 'launch-related-art');
        const copy = document.createElement('span');
        const name = document.createElement('strong');
        name.textContent = project.name;
        const description = document.createElement('small');
        const summary = String(project.description || '').trim().replace(/\s+/g, ' ');
        description.textContent = summary.length > 100 ? summary.slice(0, 99).trimEnd() + '…' : summary;
        copy.append(name, description);
        link.append(art, copy);
        row.append(link);
        list.append(row);
      }
      list.hidden = false;
    }).catch(() => {});
}

if (relatedPanel && 'IntersectionObserver' in window) {
  const observer = new IntersectionObserver(entries => {
    if (entries.some(entry => entry.isIntersecting)) {
      observer.disconnect();
      loadRelatedProjects();
    }
  }, { rootMargin: '250px' });
  observer.observe(relatedPanel);
} else if (relatedPanel) {
  loadRelatedProjects();
}

// Maker card: live follower count, Maker/Browser label and a Follow button (hidden on your own project).
const makerCard = document.querySelector('[data-launch-maker]');
if (makerCard) {
  const makerId = makerCard.dataset.launchMaker;
  const avatarImage = makerCard.querySelector('.launch-maker-avatar img');
  if (avatarImage) {
    if (avatarImage.complete && !avatarImage.naturalWidth) avatarImage.remove();
    else avatarImage.addEventListener('error', () => avatarImage.remove(), { once: true });
  }
  const compact = value => new Intl.NumberFormat('en-US', { notation: 'compact' }).format(Math.max(0, Number(value) || 0));
  (async () => {
    try {
      const response = await fetch('/api/creator-profile?id=' + encodeURIComponent(makerId), { cache: 'no-store' });
      if (!response.ok) return;
      const data = await response.json();
      const profile = data.profile || {};
      let followers = Number(data.followers) || 0;
      const projects = Array.isArray(data.projects) ? data.projects.length : 0;
      const meta = makerCard.querySelector('[data-maker-meta]');
      const role = makerCard.querySelector('[data-maker-role]');
      if (role) { const browser = profile.role === 'browser'; role.textContent = browser ? 'Browser' : 'Maker'; role.dataset.role = browser ? 'browser' : 'maker'; role.hidden = false; }
      const paintMeta = () => {
        const parts = [];
        if (profile.headline) parts.push(profile.headline);
        parts.push(`${compact(followers)} follower${followers === 1 ? '' : 's'}`);
        if (projects) parts.push(`${projects} project${projects === 1 ? '' : 's'}`);
        meta.replaceChildren(...parts.flatMap((part, index) => {
          const item = document.createElement('span'); item.textContent = part;
          if (!index) return [item];
          const dot = document.createElement('span'); dot.className = 'launch-maker-dot'; dot.setAttribute('aria-hidden', 'true'); dot.textContent = '·';
          return [dot, item];
        }));
      };
      paintMeta();
      const button = followButton('/creator?id=' + makerId, profile.name || makerCard.querySelector('strong')?.textContent, { size: 'lg' });
      if (button) {
        makerCard.querySelector('[data-maker-actions]').prepend(button);
        // Keep the follower count honest when the visitor themselves follows or unfollows.
        let before = null;
        button.addEventListener('click', () => { before = button.getAttribute('aria-pressed') === 'true'; }, true);
        new MutationObserver(() => {
          if (before === null) return;
          const now = button.getAttribute('aria-pressed') === 'true';
          if (now !== before) { followers = Math.max(0, followers + (now ? 1 : -1)); paintMeta(); before = null; }
        }).observe(button, { attributes: true, attributeFilter: ['aria-pressed'] });
      }
    } catch { /* The card still links to the profile. */ }
  })();
}
