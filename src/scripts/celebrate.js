// A short check and a few paper scraps. Reduced motion skips the whole moment.
const reduced = matchMedia('(prefers-reduced-motion: reduce)');

export function celebrate(message = 'Done') {
  if (reduced.matches) return;
  document.querySelector('.dg-celebrate')?.remove();
  const root = document.createElement('div');
  root.className = 'dg-celebrate';
  root.setAttribute('role', 'status');
  const mark = document.createElement('span');
  mark.className = 'dg-celebrate-mark';
  mark.setAttribute('aria-hidden', 'true');
  mark.textContent = '✓';
  const label = document.createElement('span');
  label.className = 'sr-only';
  label.textContent = message;
  root.append(mark, label);
  for (let i = 0; i < 16; i++) {
    const bit = document.createElement('i');
    bit.style.setProperty('--x', `${Math.round(Math.random() * 90 - 45)}px`);
    bit.style.setProperty('--y', `${Math.round(-24 - Math.random() * 72)}px`);
    bit.style.setProperty('--r', `${Math.round(Math.random() * 80 - 40)}deg`);
    bit.style.setProperty('--h', `${i % 2 ? 210 : 0}`);
    root.append(bit);
  }
  document.body.append(root);
  setTimeout(() => root.remove(), 1400);
}
