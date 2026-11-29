// Dashboard section switcher: one white "thumb" slides under the selected tab.
// It only reads state (aria-selected / aria-current) and never changes it, so tab switching stays
// owned by project-account.js and the New Launch page links keep working as plain links.
const SELECTED = '[aria-selected="true"], [aria-current="page"]';

function place(group) {
  const thumb = group.querySelector(':scope > .maker-nav-thumb');
  if (!thumb) return;
  const active = [...group.children].find(el => el !== thumb && el.matches(SELECTED));
  if (!active || !active.offsetWidth) { group.removeAttribute('data-ready'); return; }
  group.style.setProperty('--thumb-x', `${active.offsetLeft}px`);
  group.style.setProperty('--thumb-y', `${active.offsetTop}px`);
  group.style.setProperty('--thumb-w', `${active.offsetWidth}px`);
  group.style.setProperty('--thumb-h', `${active.offsetHeight}px`);
  // The first placement must not animate in from the corner.
  if (!group.hasAttribute('data-ready')) {
    group.setAttribute('data-ready', '');
    thumb.getBoundingClientRect();
    requestAnimationFrame(() => group.setAttribute('data-glide', ''));
  }
}

function start(group) {
  place(group);
  new MutationObserver(() => place(group)).observe(group, { subtree: true, attributes: true, attributeFilter: ['aria-selected', 'aria-current'] });
  if ('ResizeObserver' in window) {
    const watch = new ResizeObserver(() => place(group));
    watch.observe(group);
    for (const child of group.children) watch.observe(child);
  }
  addEventListener('resize', () => place(group), { passive: true });
  document.fonts?.ready?.then(() => place(group));
}

for (const group of document.querySelectorAll('.maker-navigation-sections')) start(group);
