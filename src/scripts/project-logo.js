import { safeSearchHref } from '../lib/discovery-search.mjs';
import { thumbSrc } from '../lib/project-thumb.mjs';

let eagerLogos = 4;
export function resolveProjectLogo(art) {
  const image = art.querySelector('img');
  if (!image) return;

  // The initials start hidden whenever there is a logo, so nothing swaps in while
  // it loads. They only come back if the image fails.
  const monogram = art.querySelector('.dg-monogram');
  const showLogo = () => { if (monogram) monogram.hidden = true; };
  const showFallback = () => { image.remove(); if (monogram) monogram.hidden = false; };
  if (image.complete) {
    if (image.naturalWidth) showLogo();
    else showFallback();
  } else {
    image.addEventListener('load', showLogo, { once: true });
    image.addEventListener('error', showFallback, { once: true });
  }
}

// A steady soft tone per name, so letter tiles look intentional rather than empty.
export const monogramTone = name => { let h = 0; for (const c of String(name || '?')) h = (h * 31 + c.codePointAt(0)) >>> 0; return String(h % 6); };

export function projectLogo(project, className, { reuseFrom } = {}) {
  const wrap = document.createElement('span');
  wrap.className = className + ' dg-project-art';
  wrap.setAttribute('aria-hidden', 'true');

  const initials = document.createElement('span');
  initials.className = 'dg-monogram';
  initials.textContent = (project.name || '?').slice(0, 2).toUpperCase();
  initials.dataset.tone = monogramTone(project.name);
  wrap.append(initials);

  const src = thumbSrc(safeSearchHref(project.image) || '');
  if (src?.startsWith('/')) {
    initials.hidden = true;
    const found = reuseFrom?.querySelector?.(`img[src="${src.replace(/"/g, '\\"')}"]`);
    const image = found || document.createElement('img');
    image.alt = project.name || '';
    image.width = 44;
    image.height = 44;
    // The first few logos sit above the fold, so they load right away (better LCP); the rest wait.
    image.loading = eagerLogos > 0 ? 'eager' : 'lazy';
    if (eagerLogos > 0) eagerLogos--;
    image.decoding = 'async';
    if (!found) image.src = src;
    wrap.append(image);
    resolveProjectLogo(wrap);
  }
  return wrap;
}
