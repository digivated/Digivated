// Display size for directory logos is 44px. Request a 2x thumbnail so the
// full uploaded image is not downloaded twice at a few hundred kilobytes.
export function thumbSrc(src, width = 96) {
  if (typeof src !== 'string' || !src.startsWith('/api/projects?image=')) return src || '';
  if (/[?&]w=\d+/.test(src)) return src;
  return `${src}&w=${width}`;
}
