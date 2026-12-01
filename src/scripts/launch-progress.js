// Section tracker for the launch form. It only reads the form, never changes it.
const bar = document.querySelector('[data-launch-progress]');
if (bar) {
  const steps = [...bar.querySelectorAll('[data-progress-for]')].map(button => ({ button, section: document.getElementById(button.dataset.progressFor) })).filter(step => step.section);
  const filled = section => {
    const fields = [...section.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]), textarea, select')].filter(field => field.required);
    return fields.length > 0 && fields.every(field => field.value.trim() && field.checkValidity());
  };
  let current = 0;
  const paint = () => steps.forEach((step, index) => {
    step.button.parentElement.classList.toggle('is-current', index === current);
    step.button.parentElement.classList.toggle('is-done', index !== current && filled(step.section));
    if (index === current) step.button.setAttribute('aria-current', 'step'); else step.button.removeAttribute('aria-current');
  });
  const select = index => { if (index >= 0 && index !== current) { current = index; paint(); } };
  document.addEventListener('focusin', event => select(steps.findIndex(step => step.section.contains(event.target))));
  document.addEventListener('input', () => paint());
  document.addEventListener('change', () => paint());
  if ('IntersectionObserver' in window) {
    const seen = new Map();
    const watcher = new IntersectionObserver(entries => {
      for (const entry of entries) seen.set(entry.target, entry.isIntersecting ? entry.intersectionRatio : 0);
      if (steps.some(step => step.section.contains(document.activeElement))) return;
      let best = -1, ratio = 0;
      steps.forEach((step, index) => { const value = seen.get(step.section) || 0; if (value > ratio) { ratio = value; best = index; } });
      select(best);
    }, { threshold: [0, .25, .5, .75, 1] });
    steps.forEach(step => watcher.observe(step.section));
  }
  for (const [index, step] of steps.entries()) step.button.addEventListener('click', () => {
    select(index);
    step.section.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
    step.section.querySelector('input:not([type=hidden]), textarea, select, button')?.focus({ preventScroll: true });
  });
  paint();
}
