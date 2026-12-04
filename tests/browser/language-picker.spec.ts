import { test, expect } from '@playwright/test';

const base = 'http://127.0.0.1:4321';

for (const width of [390, 1440]) {
  test(`footer language picker opens, stays on screen and stores the choice at ${width}px`, async ({ page, context }) => {
    await page.setViewportSize({ width, height: 900 });
    let translatorRequested = false;
    await page.route('https://translate.google.com/**', route => { translatorRequested = true; return route.fulfill({ contentType: 'text/javascript', body: '' }); });
    await page.goto(base + '/about');
    const decline = page.locator('[data-cookie-consent] button').first();
    if (await decline.isVisible().catch(() => false)) await decline.click();
    const trigger = page.locator('.dg-lang:not(.dg-lang--icon) .dg-lang-trigger');
    await trigger.evaluate(el => el.scrollIntoView({ block: 'center' }));
    await expect(trigger).toContainText('English');
    expect(translatorRequested).toBe(false);
    await trigger.click();
    const list = page.locator('#dg-lang-list');
    await expect(list).toBeVisible();
    await expect(trigger).toHaveAttribute('aria-expanded', 'true');
    const box = await list.boundingBox();
    expect(box && box.x >= 0 && box.x + box.width <= width).toBeTruthy();
    await page.keyboard.press('Escape');
    await expect(list).toBeHidden();
    await trigger.click();
    await Promise.all([page.waitForEvent('load'), list.locator('[data-lang="es"]').click()]);
    await page.locator('.dg-lang:not(.dg-lang--icon) .dg-lang-trigger').evaluate(el => el.scrollIntoView({ block: 'center' }));
    const cookie = (await context.cookies()).find(c => c.name === 'googtrans');
    expect(cookie?.value).toBe('/en/es');
    await expect.poll(() => new URL(page.url()).search).toBe('');
    await expect(page.locator('.dg-lang:not(.dg-lang--icon) .dg-lang-trigger')).toContainText('Español');
    await expect.poll(() => translatorRequested).toBe(true);
    await page.locator('.dg-lang:not(.dg-lang--icon) .dg-lang-trigger').evaluate(el => el.scrollIntoView({ block: 'center' }));
    await page.locator('.dg-lang:not(.dg-lang--icon) .dg-lang-trigger').click();
    await Promise.all([page.waitForEvent('load'), page.locator('#dg-lang-list [data-lang="en"]').click()]);
    expect((await context.cookies()).find(c => c.name === 'googtrans')).toBeUndefined();
    await expect(page.locator('.dg-lang:not(.dg-lang--icon) .dg-lang-trigger')).toContainText('English');
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
  });
}

for (const width of [390, 1440]) {
  test(`header language icon is small, opens a menu under it and stays on screen at ${width}px`, async ({ page, context }) => {
    await page.setViewportSize({ width, height: 900 });
    await page.route('https://translate.google.com/**', route => route.fulfill({ contentType: 'text/javascript', body: '' }));
    await page.goto(base + '/');
    const trigger = page.locator('.dg-shell .dg-lang--icon .dg-lang-trigger');
    await expect(trigger).toBeVisible();
    const t = await trigger.boundingBox();
    expect(t && t.width <= 40 && t.height <= 40).toBeTruthy();
    expect(t && t.x >= 0 && t.x + t.width <= width).toBeTruthy();
    await expect(trigger).toHaveAttribute('aria-label', /Language/);
    await trigger.click();
    const list = page.locator('#dg-lang-list-header');
    await expect(list).toBeVisible();
    const box = await list.boundingBox();
    expect(box && box.x >= 0 && box.x + box.width <= width).toBeTruthy();
    expect(box && box.y >= 0 && box.y + box.height <= 900).toBeTruthy();
    await page.keyboard.press('Escape');
    await expect(list).toBeHidden();
    await trigger.click();
    await Promise.all([page.waitForEvent('load'), list.locator('[data-lang="fr"]').click()]);
    expect((await context.cookies()).find(c => c.name === 'googtrans')?.value).toBe('/en/fr');
    await expect.poll(() => new URL(page.url()).search).toBe('');
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
  });
}
