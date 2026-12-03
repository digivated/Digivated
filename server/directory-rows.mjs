import { categoryPath, clipText } from '../src/lib/public-slug.mjs';
import { thumbSrc } from '../src/lib/project-thumb.mjs';

const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export function directoryRows(projects, { limit = 48, offset = 0 } = {}) {
  return projects.slice(offset, offset + limit).map((project, index) => {
    const eager = index < 4;
    const name = esc(project.name);
    const page = esc(project.pageUrl);
    const description = esc(clipText(project.description, 140));
    const category = project.category ? `<a href="${esc(categoryPath(project.category))}">${esc(project.category)}</a>` : '';
    const src = thumbSrc(project.image || '');
    const logo = src
      ? `<img alt="${name}" width="44" height="44" loading="${eager ? 'eager' : 'lazy'}" decoding="async" src="${esc(src)}">`
      : `<span class="dg-monogram">${esc(String(project.name || '?').slice(0, 2).toUpperCase())}</span>`;
    return `<li class="dg-row dg-dir-row dg-project-tile"><span class="dg-logo-link" aria-hidden="true"><span class="dg-logo dg-project-art">${logo}</span></span><div class="dg-main"><h3><a href="${page}">${name}</a></h3>${description ? `<p class="dg-tagline">${description}</p>` : ''}<p class="dg-meta">${category}</p></div></li>`;
  }).join('');
}

export function categoryLinks(groups) {
  return groups.map(([name, items]) => {
    const sample = items.slice(0, 3).map(item => item.name).join(', ');
    return `<li><a href="${esc(categoryPath(name))}"><strong>${esc(name)}</strong>${sample ? `<small>${esc(sample)}</small>` : ''}<span aria-label="${items.length} products">${items.length}</span></a></li>`;
  }).join('');
}
