// Footer language picker. English is the site's own language and loads nothing extra.
// Picking another language stores Google's "googtrans" cookie and reloads; on every page
// where that cookie asks for a translation, Google's page translator is loaded on demand
// and translates the page in place (same domain, so sign-in and live data keep working).
const COOKIE = 'googtrans';
const PARAM = 'dg_lang';
const SCRIPT = 'https://translate.google.com/translate_a/element.js?cb=dgTranslateInit';

function chosenLanguage() {
  const match = document.cookie.match(/(?:^|;\s*)googtrans=\/[^/;]*\/([^;]+)/);
  return match ? decodeURIComponent(match[1]) : 'en';
}

function domains() {
  const host = location.hostname;
  const parts = host.split('.');
  const list = ['', host];
  if (parts.length > 1) list.push('.' + parts.slice(-2).join('.'));
  return list;
}

function setLanguage(code) {
  for (const domain of domains()) {
    const scope = `; path=/${domain ? `; domain=${domain}` : ''}`;
    document.cookie = `${COOKIE}=; max-age=0${scope}`;
  }
  if (code !== 'en') document.cookie = `${COOKIE}=/en/${code}; path=/; max-age=31536000; SameSite=Lax`;
  try { localStorage.setItem('dg-language', code); } catch {}
  if (code === 'en') location.reload();
  else location.replace(withParam(code));
}

// A page the browser already has in its cache comes back with the policy it was first served
// with, which blocks the translator. Asking for the address with an extra parameter always
// fetches a fresh copy with the translator's policy; the parameter is removed once it loads.
function withParam(code) {
  const url = new URL(location.href);
  url.searchParams.set(PARAM, code);
  return url.toString();
}

function stripParam() {
  const url = new URL(location.href);
  if (!url.searchParams.has(PARAM)) return false;
  url.searchParams.delete(PARAM);
  history.replaceState(history.state, '', url.pathname + url.search + url.hash);
  return true;
}

function loadTranslator(languages, code, fresh) {
  if (window.__dgTranslateLoading) return;
  window.__dgTranslateLoading = true;
  document.addEventListener('securitypolicyviolation', event => {
    if (fresh || !String(event.blockedURI).startsWith('https://translate.google.com')) return;
    location.replace(withParam(code));
  });
  const host = document.createElement('div');
  host.id = 'dg-translate-host';
  host.hidden = true;
  document.body.append(host);
  window.dgTranslateInit = () => {
    const g = window.google;
    if (!g?.translate?.TranslateElement) return;
    new g.translate.TranslateElement({ pageLanguage: 'en', includedLanguages: languages.join(','), autoDisplay: false }, 'dg-translate-host');
  };
  const script = document.createElement('script');
  script.src = SCRIPT;
  script.async = true;
  document.head.append(script);
}

function init(picker) {
  if (picker.dataset.ready) return;
  picker.dataset.ready = '1';
  const trigger = picker.querySelector('.dg-lang-trigger');
  const list = picker.querySelector('.dg-lang-list');
  const label = picker.querySelector('[data-lang-current]');
  const options = [...list.querySelectorAll('[data-lang]')];
  const codes = options.map(o => o.dataset.lang);
  let current = chosenLanguage();
  if (!codes.includes(current)) current = 'en';
  const active = options.find(o => o.dataset.lang === current);
  label.textContent = active.textContent;
  trigger.setAttribute('aria-label', `Language: ${active.textContent}. Change language`);
  options.forEach(o => o.setAttribute('aria-selected', String(o === active)));
  const fresh = stripParam();
  if (current !== 'en') loadTranslator(codes.filter(c => c !== 'en'), current, fresh);

  const open = () => {
    // open toward whichever side has room, so the menu never runs off a narrow screen
    const rect = trigger.getBoundingClientRect();
    const iconOnly = picker.classList.contains('dg-lang--icon');
    picker.dataset.align = (iconOnly ? rect.right - 208 >= 0 : rect.left + 208 > document.documentElement.clientWidth) ? 'end' : 'start';
    const below = window.innerHeight - rect.bottom;
    picker.dataset.flip = iconOnly && below < 340 && rect.top > below ? 'up' : 'down';
    list.hidden = false;
    trigger.setAttribute('aria-expanded', 'true');
    (active || options[0]).focus();
  };
  const close = (focus = true) => {
    if (list.hidden) return;
    list.hidden = true;
    trigger.setAttribute('aria-expanded', 'false');
    if (focus) trigger.focus();
  };
  const choose = option => {
    close(false);
    if (option.dataset.lang !== current) setLanguage(option.dataset.lang);
  };

  trigger.addEventListener('click', () => (list.hidden ? open() : close()));
  trigger.addEventListener('keydown', event => {
    if (event.key === 'ArrowDown' || event.key === 'ArrowUp') { event.preventDefault(); open(); }
  });
  list.addEventListener('click', event => {
    const option = event.target.closest('[data-lang]');
    if (option) choose(option);
  });
  list.addEventListener('keydown', event => {
    const i = options.indexOf(document.activeElement);
    if (event.key === 'ArrowDown') { event.preventDefault(); options[(i + 1) % options.length].focus(); }
    else if (event.key === 'ArrowUp') { event.preventDefault(); options[(i - 1 + options.length) % options.length].focus(); }
    else if (event.key === 'Home') { event.preventDefault(); options[0].focus(); }
    else if (event.key === 'End') { event.preventDefault(); options[options.length - 1].focus(); }
    else if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); if (i >= 0) choose(options[i]); }
    else if (event.key === 'Escape') { event.preventDefault(); close(); }
    else if (event.key === 'Tab') close(false);
  });
  document.addEventListener('click', event => { if (!picker.contains(event.target)) close(false); });
}

const run = () => document.querySelectorAll('[data-lang-picker]').forEach(init);
run();
document.addEventListener('astro:page-load', run);
