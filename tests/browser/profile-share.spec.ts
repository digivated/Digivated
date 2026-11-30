import { expect, test } from '@playwright/test';
const base = 'http://127.0.0.1:4321';
const id = '6aee1863-8e23-4fad-b2fa-939a56e17cd2';
async function open(page) {
  await page.route('**/api/**', route => route.fulfill({ json: { ready: false, items: [], comments: [], next: null } }));
  await page.route('**/api/creator-profile*', route => {
    const url = new URL(route.request().url());
    if (url.searchParams.get('action') === 'posts') return route.fulfill({ json: { posts: [], next: null } });
    return route.fulfill({ json: { profile: { id, name: 'Codotx', bio: '', website: '', social: '', role: 'maker', logoUrl: '' }, projects: [], followers: 0, followingCount: 0, following: false, ownProfile: false } });
  });
  await page.goto(`${base}/creator?id=${id}&utm_source=x`);
  await expect(page.locator('#creator-title')).toHaveText('Codotx');
}

test('Share profile copies a clean profile link on desktop and says so on the button', async ({ page, context }) => {
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  await open(page);
  await page.getByRole('button', { name: 'Share profile' }).click();
  await expect(page.locator('#creator-share')).toHaveText('Link copied');
  await expect(page.locator('#creator-action-status')).toHaveText('Profile link copied.');
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(`${base}/creator?id=${id}`);
  await expect(page.locator('#creator-share')).toHaveText('Share profile', { timeout: 4000 });
});

test('Share profile opens the phone share sheet with the profile link', async ({ browser }) => {
  const context = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
  const page = await context.newPage();
  await page.addInitScript(() => { (window as any).__shared = null; Object.defineProperty(navigator, 'share', { value: (data: unknown) => { (window as any).__shared = data; return Promise.resolve(); }, configurable: true }); });
  await open(page);
  await page.getByRole('button', { name: 'Share profile' }).tap();
  expect(await page.evaluate(() => (window as any).__shared)).toEqual({ title: 'Codotx on Digivated', url: `${base}/creator?id=${id}` });
  await context.close();
});

test('Share profile still gives a copyable link when copying is blocked', async ({ page }) => {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, 'clipboard', { value: { writeText: () => Promise.reject(new Error('blocked')) }, configurable: true });
    document.execCommand = () => false;
  });
  await open(page);
  await page.getByRole('button', { name: 'Share profile' }).click();
  await expect(page.getByRole('textbox', { name: 'Profile link' })).toHaveValue(`${base}/creator?id=${id}`);
});
