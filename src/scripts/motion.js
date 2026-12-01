// Timings and easing from the editable Digivated Figma motion tracks.
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
let toast, toastTimer;
function ensureToast() {
  if (toast) return;
  toast = document.createElement('p');
  toast.className = 'motion-toast';
  toast.setAttribute('role', 'status');
  toast.setAttribute('popover', 'manual');
  document.body.append(toast);
}
function presentToast() {
  if (typeof toast.showPopover === 'function') {
    try { if (!toast.matches(':popover-open')) toast.showPopover(); } catch { /* already open */ }
    return;
  }
  toast.hidden = false;
}
function dismissToast() {
  if (typeof toast.hidePopover === 'function' && toast.matches(':popover-open')) {
    try { toast.hidePopover(); } catch { /* already closed */ }
    return;
  }
  toast.hidden = true;
}
export function showToast(message, undo) {
  ensureToast();
  toast.replaceChildren(document.createTextNode(message));
  if (typeof undo === 'function') {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = 'Undo';
    button.addEventListener('click', () => {
      dismissToast();
      clearTimeout(toastTimer);
      Promise.resolve(undo()).catch(() => {});
    });
    toast.append(document.createTextNode(' '), button);
  }
  presentToast();
  clearTimeout(toastTimer);
  toastTimer = setTimeout(dismissToast, typeof undo === 'function' ? 6000 : 2600);
}
export function popControl(button) {
  const icon = button?.querySelector('svg') || button;
  if (!icon?.animate || reduced.matches) return;
  icon.getAnimations().forEach(animation => animation.cancel());
  icon.animate([
    {scale:'1', offset:0, easing:'ease-out'},
    {scale:'1.16', offset:.375, easing:'ease-out'},
    {scale:'1', offset:1},
  ], {duration:320});
}
export function cardFeedback(button, message, positive = true) {
  showToast(message);
  if (positive) popControl(button);
}

for (const nav of document.querySelectorAll('.project-collections, .resource-topics')) {
  const indicator = document.createElement('span');
  indicator.className = 'motion-tab-indicator';
  indicator.setAttribute('aria-hidden', 'true');
  nav.append(indicator);
  let initialized = false;
  const sync = () => {
    const active = nav.querySelector('button[aria-pressed="true"]');
    if (!active) return;
    indicator.style.width = `${active.offsetWidth}px`;
    indicator.style.translate = `${active.offsetLeft}px 0`;
    if (!initialized) {
      requestAnimationFrame(() => nav.classList.add('has-motion-tabs'));
      initialized = true;
    }
  };
  const observer = new MutationObserver(sync);
  observer.observe(nav, {attributes:true, subtree:true, attributeFilter:['aria-pressed']});
  const resize = new ResizeObserver(sync);
  resize.observe(nav);
  for (const button of nav.querySelectorAll('button')) resize.observe(button);
  document.fonts.ready.then(sync);
  sync();
}
