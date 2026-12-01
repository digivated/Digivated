// Paints only badges the server already earned. Missing or empty stays blank.
export function paintMakerBadges(host, badges) {
  if (!host) return;
  host.querySelectorAll('.maker-badge').forEach(node => node.remove());
  if (!Array.isArray(badges)) return;
  for (const badge of badges) {
    if (!badge || typeof badge.label !== 'string' || !badge.label.trim()) continue;
    const mark = document.createElement('span');
    mark.className = 'maker-badge';
    mark.textContent = badge.label.trim();
    host.append(mark);
  }
}
