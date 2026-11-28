import { test, expect } from '@playwright/test';
import { assertPrivateSentryReporting } from './assert-sentry';

// Public production flows only: never submit a payment or creator key.
test('Digivated discovery, view counts, and Stripe plans', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', error => errors.push(error.name));
  const response = await page.goto('https://digivated.com/');
  expect(response?.status()).toBe(200);
  await expect(page.locator('#home-title')).toBeVisible();
  await page.locator('.notebook-navigation>summary').click();
  await expect(page.locator('#explore-navigation').getByRole('link',{name:'News',exact:true})).toHaveAttribute('href','/news');
  await page.keyboard.press('Escape');
  const newsResponse = await page.request.get('https://digivated.com/api/news');
  expect(newsResponse.status()).toBe(200);
  const news = await newsResponse.json();
  expect(Array.isArray(news.items)).toBe(true);
  for (const story of news.items) {
    expect(story.sourceUrl).toMatch(/^https:\/\//);
    expect(Number.isFinite(Date.parse(story.sourcePublishedAt))).toBe(true);
  }
  const resourcesResponse = await page.goto('https://digivated.com/resources');
  expect(resourcesResponse?.status()).toBe(200);
  await expect(page.getByRole('heading', { name: 'Tools', exact: true })).toBeVisible();
  const projectsResponse = await page.request.get('https://digivated.com/api/projects');
  expect(projectsResponse.status()).toBe(200);
  const { items } = await projectsResponse.json();
  expect(Array.isArray(items)).toBe(true);
  for (const project of items) {
    expect(Number.isSafeInteger(project.views)).toBe(true);
    expect(project.views).toBeGreaterThanOrEqual(0);
  }
  // Bot-excluded probe verifies the endpoint without inflating real counts.
  const viewsResponse = await page.request.post('https://digivated.com/api/project-views?id=monitor-probe', { headers: { origin: 'https://digivated.com', 'user-agent': 'Digivated-monitor-bot' } });
  expect(viewsResponse.status()).toBe(200);
  expect((await viewsResponse.json()).views).toBeNull();
  await page.goto('https://digivated.com/shop');
  await expect(page.getByRole('heading', { name: 'Pricing', exact: true })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Start free' })).toHaveAttribute('href', '/new-launch#project-form');
  await expect(page.locator('[data-checkout-plan="starter"]')).toBeEnabled();
  await expect(page.locator('[data-checkout-plan="member"]')).toBeEnabled();
  await page.getByText('How do project limits work?').click();
  await expect(page.getByText('Live and pending projects both count.', { exact: false })).toBeVisible();
  expect(errors).toEqual([]);
  await assertPrivateSentryReporting(page);
});
