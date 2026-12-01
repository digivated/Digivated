// Line drawings in the same quiet silver as the 404 page. No remote images.
const ARTS = {
  threads: '<svg viewBox="0 0 80 64" width="80" height="64" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="8" y="10" width="64" height="40" rx="8"/><path d="M24 50 v8 l10-8"/><path d="M20 26 h28 M20 34 h18"/></svg>',
  points: '<svg viewBox="0 0 80 64" width="80" height="64" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="40" cy="32" r="16"/><path d="M40 22 v20 M32 32 h16"/></svg>',
  filter: '<svg viewBox="0 0 80 64" width="80" height="64" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="34" cy="30" r="12"/><path d="M43 39 l14 12"/><path d="M18 18 h10 M52 16 h12"/></svg>',
  error: '<svg viewBox="0 0 80 64" width="80" height="64" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="14" y="12" width="52" height="40" rx="8"/><path d="M30 28 l20 16 M50 28 l-20 16"/></svg>',
};

export function emptyState({ kind = 'filter', title, description, actions = [] } = {}) {
  const wrap = document.createElement('div');
  wrap.className = 'dg-empty';
  const art = document.createElement('div');
  art.className = 'dg-empty-art';
  art.setAttribute('aria-hidden', 'true');
  art.innerHTML = ARTS[kind] || ARTS.filter;
  const heading = document.createElement('h3');
  heading.textContent = title;
  const copy = document.createElement('p');
  copy.textContent = description || '';
  wrap.append(art, heading);
  if (description) wrap.append(copy);
  if (actions.length) {
    const row = document.createElement('div');
    row.className = 'dg-empty-actions';
    for (const action of actions) {
      const node = document.createElement(action.href ? 'a' : 'button');
      node.className = action.className || 'button';
      node.textContent = action.label;
      if (action.href) node.href = action.href;
      else { node.type = 'button'; node.addEventListener('click', action.onClick); }
      row.append(node);
    }
    wrap.append(row);
  }
  return wrap;
}
