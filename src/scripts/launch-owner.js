import { accountSession } from './account-session.js';
import { prepareScreenshot } from './submission-image.js';

export async function mountOwnerTools() {
  const id = document.querySelector('[data-like-type="project"][data-like-id]')?.dataset.likeId || '';
  if (!/^[a-z0-9][a-z0-9-]{0,99}$/.test(id)) return;
  const { state, session } = await accountSession({ optional: true });
  if (state !== 'signed-in' || !session?.access_token) return;
  const response = await fetch('/api/project-account', { headers: { Authorization: `Bearer ${session.access_token}` }, cache: 'no-store' });
  if (!response.ok) return;
  const data = await response.json();
  if (!data.submissions?.some(item => item.id === id)) return;
  const heading = document.querySelector('#launch-about');
  const description = document.querySelector('[data-launch-description]');
  if (!heading || !description || heading.querySelector('[data-edit-launch]')) return;
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'launch-edit-pencil';
  button.dataset.editLaunch = 'true';
  button.setAttribute('aria-label', 'Edit tagline and screenshots');
  button.textContent = 'Edit';
  heading.append(button);
  button.addEventListener('click', () => openEditor(session.access_token, id, description, button));
}

function openEditor(token, id, description, pencil) {
  if (document.querySelector('.launch-edit-panel')) return;
  const panel = document.createElement('form');
  panel.className = 'launch-edit-panel';
  panel.addEventListener('submit', event => event.preventDefault());
  const label = document.createElement('label');
  label.textContent = 'Tagline';
  const field = document.createElement('textarea');
  field.maxLength = 600;
  field.required = true;
  field.value = description.textContent.trim();
  label.append(field);
  const shots = document.createElement('div');
  shots.className = 'launch-edit-shots';
  const rows = [...document.querySelectorAll('[data-shot-kind="gallery"]')].map(figure => ({
    index: Number(figure.dataset.galleryIndex),
    alt: figure.querySelector('figcaption')?.textContent?.trim() || 'Screenshot',
    src: figure.querySelector('img')?.getAttribute('src') || '',
    file: null,
    removed: false,
    node: null,
  }));
  const status = document.createElement('p');
  status.className = 'launch-edit-status';
  status.setAttribute('role', 'status');
  const paint = () => {
    shots.replaceChildren();
    rows.forEach((row, position) => {
      if (row.removed) return;
      const item = document.createElement('div');
      item.className = 'launch-edit-shot';
      if (row.src) { const image = document.createElement('img'); image.src = row.src; image.alt = ''; item.append(image); }
      const alt = document.createElement('input');
      alt.value = row.alt;
      alt.maxLength = 240;
      alt.setAttribute('aria-label', `Description for screenshot ${position + 1}`);
      alt.addEventListener('input', () => { row.alt = alt.value; });
      const replace = document.createElement('input');
      replace.type = 'file';
      replace.accept = 'image/jpeg,image/png,image/webp';
      replace.setAttribute('aria-label', 'Replace screenshot');
      replace.addEventListener('change', () => {
        const file = replace.files?.[0];
        if (!file) return;
        if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) { status.textContent = 'Use a JPG, PNG, or WebP screenshot.'; return; }
        if (file.size > 12 * 1024 * 1024) { status.textContent = 'Choose a screenshot smaller than 12 MB.'; return; }
        row.file = file;
        row.src = URL.createObjectURL(file);
        status.textContent = '';
        paint();
      });
      const remove = document.createElement('button');
      remove.type = 'button';
      remove.textContent = 'Remove';
      remove.addEventListener('click', () => { row.removed = true; paint(); });
      item.append(alt, replace, remove);
      shots.append(item);
    });
  };
  paint();
  const add = document.createElement('button');
  add.type = 'button';
  add.textContent = 'Add screenshot';
  add.addEventListener('click', () => {
    if (rows.filter(row => !row.removed).length >= 3) { status.textContent = 'Use up to three gallery screenshots.'; return; }
    const picker = document.createElement('input');
    picker.type = 'file';
    picker.accept = 'image/jpeg,image/png,image/webp';
    picker.addEventListener('change', () => {
      const file = picker.files?.[0];
      if (!file) return;
      if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) { status.textContent = 'Use a JPG, PNG, or WebP screenshot.'; return; }
      rows.push({ index: -1, alt: 'Screenshot', src: URL.createObjectURL(file), file, removed: false });
      status.textContent = '';
      paint();
    });
    picker.click();
  });
  const actions = document.createElement('div');
  actions.className = 'launch-edit-actions';
  const save = document.createElement('button');
  save.type = 'button';
  save.className = 'button primary';
  save.textContent = 'Save';
  const cancel = document.createElement('button');
  cancel.type = 'button';
  cancel.className = 'button';
  cancel.textContent = 'Cancel';
  cancel.addEventListener('click', () => panel.remove());
  save.addEventListener('click', async () => {
    const tagline = field.value.trim();
    if (tagline.length < 20 || tagline.length > 600) { status.textContent = 'Use a tagline of 20 to 600 characters.'; return; }
    save.disabled = true; cancel.disabled = true; add.disabled = true;
    status.textContent = 'Saving…';
    try {
      const gallery = [];
      for (const row of rows) {
        if (row.removed) continue;
        const alt = row.alt.trim() || 'Screenshot';
        if (row.file) gallery.push({ image: await prepareScreenshot(row.file), alt });
        else if (row.index >= 0) gallery.push({ keep: row.index, alt });
      }
      const response = await fetch('/api/project-account?action=edit-listing', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({ id, description: tagline, gallery }),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.error || 'Could not save those changes. Try again.');
      description.textContent = data.description || tagline;
      location.reload();
    } catch (error) {
      status.textContent = error.message || 'Could not save those changes. Try again.';
      save.disabled = false; cancel.disabled = false; add.disabled = false;
    }
  });
  actions.append(save, cancel);
  const note = document.createElement('p');
  note.className = 'launch-edit-note';
  note.textContent = 'Gallery screenshots update here. Your listing logo stays as it is.';
  panel.append(label, note, shots, add, status, actions);
  description.after(panel);
  pencil.setAttribute('aria-expanded', 'true');
  field.focus();
}
