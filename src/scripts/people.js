// People: find makers and members and follow them, like "Who to follow" on X and the
// makers list on Product Hunt. Reads the public profile list; Follow uses the shared buttons.
import { followButton } from './follow-controls.js';

const root = document.querySelector('[data-people]');
if (root) {
  const list = root.querySelector('[data-people-list]');
  const status = root.querySelector('[data-people-status]');
  const more = root.querySelector('[data-people-more]');
  const search = root.querySelector('[data-people-search]');
  const filters = [...root.querySelectorAll('[data-people-filter]')];
  const PAGE = 48; // follow state is read in batches; keep each render within one batch
  let people = [], shown = PAGE, filter = 'all', query = '', next = 0, loading = false;
  const el = (tag, className, text) => { const node = document.createElement(tag); if (className) node.className = className; if (text != null) node.textContent = text; return node; };

  const card = person => {
    const item = el('li', 'people-card');
    const href = '/creator?id=' + encodeURIComponent(person.id);
    const link = el('a', 'people-link'); link.href = href;
    const face = el('span', 'people-avatar'); face.setAttribute('aria-hidden', 'true');
    face.textContent = String(person.name || 'M').trim().slice(0, 1).toUpperCase();
    if (person.logoUrl) { const image = new Image(); image.src = person.logoUrl; image.alt = ''; image.loading = 'lazy'; image.decoding = 'async'; image.addEventListener('error', () => image.remove(), { once: true }); face.append(image); }
    const copy = el('span', 'people-copy');
    const name = el('span', 'people-name');
    name.append(el('strong', null, person.name));
    name.append(el('span', 'people-role', person.role === 'browser' ? 'Browser' : 'Maker'));
    copy.append(name);
    const about = person.headline || person.bio;
    if (about) copy.append(el('span', 'people-about', about));
    link.append(face, copy);
    item.append(link);
    const follow = followButton(href, person.name, { size: 'lg' });
    if (follow) item.append(follow);
    return item;
  };

  const visible = () => {
    const words = query.toLowerCase().split(/\s+/).filter(Boolean);
    return people.filter(person => (filter === 'all' || (person.role === 'browser' ? 'browser' : 'maker') === filter)
      && words.every(word => `${person.name} ${person.headline || ''} ${person.bio || ''}`.toLowerCase().includes(word)));
  };

  const render = () => {
    const matches = visible();
    list.replaceChildren(...matches.slice(0, shown).map(card));
    more.hidden = matches.length <= shown && next == null;
    if (!people.length) status.textContent = 'No public profiles yet.';
    else if (!matches.length) status.textContent = query ? `No one matches “${query}”.` : 'No one here yet.';
    else status.textContent = `${matches.length}${next != null ? '+' : ''} ${matches.length === 1 ? 'person' : 'people'}`;
  };

  const load = async () => {
    if (loading || next == null) return;
    loading = true; more.disabled = true;
    try {
      const response = await fetch('/api/creator-profile?action=discover' + (next ? `&offset=${next}` : ''), { cache: 'no-store', signal: AbortSignal.timeout(12000) });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw Error(data.error || 'People are temporarily unavailable.');
      const seen = new Set(people.map(person => person.id));
      people = people.concat((data.creators || []).filter(person => person?.id && person.name && !seen.has(person.id)));
      next = Number.isInteger(data.next) ? data.next : null;
      render();
    } catch (error) {
      status.textContent = error.name === 'TimeoutError' ? 'People are taking too long to load. Try again shortly.' : (error.message || 'People are temporarily unavailable.');
    } finally { loading = false; more.disabled = false; }
  };

  more.addEventListener('click', async () => {
    shown += PAGE;
    if (visible().length < shown && next != null) await load();
    render();
  });
  let typing = 0;
  search.addEventListener('input', () => { clearTimeout(typing); typing = setTimeout(() => { query = search.value.trim().slice(0, 60); shown = PAGE; render(); }, 120); });
  for (const button of filters) button.addEventListener('click', () => {
    filter = button.dataset.peopleFilter; shown = PAGE;
    filters.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    render();
  });
  load();
}
