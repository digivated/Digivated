// The bar holds the main destinations. On smaller screens they move into the menu.
export const primaryLinks = [
  ['/', 'Home'],
  ['/categories', 'Categories'],
  ['/news', 'News'],
  ['/threads', 'Threads'],
  ['/tools', 'Tools'],
  ['/feedback-points', 'Feedback Points'],
  ['/shop', 'Pricing'],
  ['/dashboard', 'Dashboard'],
];
export function isNavigationCurrent(path, href) {
  return !href.includes('?') && (
    path === href || (href !== '/' && path.startsWith(href + '/')) ||
    (href === '/categories' && (path === '/discover' || path === '/launch-template' || path.startsWith('/projects/'))) ||
    (href === '/shop' && ['/membership', '/products', '/promote', '/founding-members'].includes(path))
  );
}
// Essential footer shortcuts.
export const footerGroups = [
  { title: 'Explore', links: [['/discover', 'Directory'], ['/categories', 'Categories'], ['/shop', 'Pricing']] },
  { title: 'Makers', links: [['/new-launch', 'Submit a product'], ['/badges', 'Embed badges'], ['/dashboard?tab=settings', 'Email settings']] },
  { title: 'Company', links: [['/about', 'About'], ['/privacy', 'Privacy'], ['/terms', 'Terms']] },
];

export const socialProfiles = [
  'https://x.com/digivatedx',
  'https://www.pinterest.com/digivated/',
];
