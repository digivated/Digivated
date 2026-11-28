import { expect, test } from '@playwright/test';

test('owner can compare traffic and inspect one source on mobile', async ({page}) => {
  await page.setViewportSize({width:375,height:850});
  const errors: string[] = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.route('**/api/admin*', route => {
    const params = new URL(route.request().url()).searchParams;
    if (!params.has('action')) return route.fulfill({json:{csrf:'fixture'}});
    const days = params.get('days');
    if (params.get('view') === 'campaigns') {
      expect(days).toBe('7');
      return route.fulfill({json:{status:'ready',campaigns:[{campaign:'weekly_launches',source:'invstr',medium:'referral',sessions:14}]}});
    }
    const source = params.get('source');
    if (source) {
      expect(source).toBe('invstr.app / referral');
      expect(days).toBe('7');
      return route.fulfill({json:{status:'ready',source,landingPages:[{path:'/news',sessions:16}],actions:[{name:'project_submit',count:2}]}});
    }
    return route.fulfill({json:{
      status:'ready',period:'Last '+days+' complete days',
      totals:{activeUsers:30,sessions:70,pageViews:100},
      previousTotals:{activeUsers:20,sessions:50,pageViews:70},
      sources:[
        {label:'bing / organic',sessions:25,previous:23},
        {label:'invstr.app / referral',sessions:16,previous:0},
        {label:'example.com / referral',sessions:0,previous:20},
      ],
      pages:[{path:'/discover',views:44,previous:20}],actions:[],trend:[],
    }});
  });
  await page.goto('http://127.0.0.1:4321/admin/analytics');
  await expect(page.locator('#analytics-sources')).toContainText('+16 · New');
  await page.getByLabel('Date range').selectOption('7');
  await expect(page.locator('#analytics-period')).toContainText('Last 7 complete days');
  await page.getByLabel('Sort sources').selectOption('change');
  await expect(page.locator('#analytics-sources .analytics-row').first()).toContainText('example.com / referral');
  const source = page.getByRole('button',{name:'invstr.app / referral'});
  await source.click();
  await expect(page.locator('#analytics-landing-pages')).toContainText('/news');
  await expect(page.locator('#analytics-source-events')).toContainText('Projects submitted');
  await page.getByRole('button',{name:'Close details'}).click();
  await expect(source).toBeFocused();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.getByText('Campaign tracking',{exact:true}).click();
  await page.getByLabel('Destination').selectOption('/news?category=indie-building');
  await page.getByLabel('Source',{exact:true}).fill('Invstr');
  await page.getByLabel('Campaign',{exact:true}).fill('weekly_launches');
  await page.getByRole('button',{name:'Build link'}).click();
  await expect(page.getByLabel('Tagged link')).toHaveValue('https://digivated.com/news?category=indie-building&utm_source=invstr&utm_medium=referral&utm_campaign=weekly_launches');
  await page.getByRole('button',{name:'Load campaign sessions'}).click();
  await expect(page.locator('#analytics-campaign-rows')).toContainText('weekly_launches · invstr / referral');
  expect(errors).toEqual([]);
});
