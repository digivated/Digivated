// The sidebar (and the phone menu) shows New Launch plus these main destinations.
export const primaryLinks = [
  ['/', 'Home'],
  ['/discover', 'Directory'],
  ['/threads', 'Threads'],
  ['/people', 'People'],
  ['/news', 'News'],
  ['/pricing', 'Pricing'],
];
// Everything else sits under a "More" pill, which opens on its own on these pages.
export const moreLinks = [
  ['/tools', 'Tools'],
  ['/points', 'Feedback Points'],
  ['/dashboard', 'Dashboard'],
];
export function isNavigationCurrent(path, href) {
  return !href.includes('?') && (
    path === href || (href !== '/' && path.startsWith(href + '/')) ||
    (href === '/discover' && (path === '/categories' || path.startsWith('/categories/') || path === '/projects' || path === '/launch-template' || path.startsWith('/projects/'))) ||
    (href === '/tools' && path.startsWith('/tools/')) ||
    (href === '/pricing' && ['/membership', '/products', '/promote', '/founding-members'].includes(path))
  );
}
// Essential footer shortcuts.
export const footerGroups = [
  { title: 'Explore', links: [['/categories', 'Categories'], ['/projects', 'All projects'], ['/pricing', 'Pricing']] },
  { title: 'Makers', links: [['/launch', 'Submit a product'], ['/how-to-launch', 'How to launch'], ['/badges', 'Embed badges'], ['/dashboard?tab=settings', 'Email settings']] },
  { title: 'Company', links: [['/about', 'About'], ['/faq', 'FAQ'], ['/about#about-contact', 'Contact'], ['/about#editorial-policy', 'Editorial policy'], ['/privacy', 'Privacy'], ['/terms', 'Terms']] },
];

export const socialProfiles = [
  'https://x.com/digivatedx',
  'https://www.pinterest.com/digivated/',
];
