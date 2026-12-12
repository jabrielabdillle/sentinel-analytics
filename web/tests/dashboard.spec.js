import {test,expect} from '@playwright/test';

test('overview and transaction investigation',async({page})=>{
 await page.goto('');await expect(page.getByText('32,254',{exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Investigations',exact:true}).click();
 await page.getByLabel('Search transaction, customer, terminal').fill('impossible-id');
 await expect(page.getByText('No transactions match these filters.')).toBeVisible();
 await page.getByLabel('Search transaction, customer, terminal').fill('');
 await page.locator('tbody button').first().click();
 await expect(page.getByRole('region',{name:'Transaction detail'})).toBeVisible();
 await page.getByRole('button',{name:'Mark reviewed locally'}).click();
 await expect(page.getByRole('status')).toContainText('reviewed locally');
});
test('zero capacity removes all reviews',async({page})=>{
 await page.goto('');await page.getByRole('button',{name:'Policy lab',exact:true}).click();
 await page.getByLabel('Daily review capacity',{exact:true}).fill('0');
 await expect(page.locator('.stat').nth(1).locator('strong')).toHaveText('0');
 await expect(page.locator('.stat').nth(2).locator('strong')).toHaveText('0 SMU');
});
test('models and source evidence',async({page})=>{
 await page.goto('');await page.getByRole('button',{name:'Models',exact:true}).click();
 await expect(page.getByRole('heading',{name:'Chronological model comparison'})).toBeVisible();
 await expect(page.getByText('Isolation Forest',{exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Data quality',exact:true}).click();
 await expect(page.getByRole('heading',{name:'Source and lineage'})).toBeVisible();
});
test('loading failure supports retry',async({page})=>{
 await page.route('**/report.json',route=>route.abort());await page.goto('');
 await expect(page.getByRole('alert')).toBeVisible();
 await page.unroute('**/report.json');await page.getByRole('button',{name:'Retry loading'}).click();
 await expect(page.getByText('32,254',{exact:true})).toBeVisible();
});
test('responsive layouts and screenshot',async({page})=>{
 for(const width of [1440,1024,768,390,320]){
  await page.setViewportSize({width,height:900});await page.goto('');
  await expect(page.getByText('32,254',{exact:true})).toBeVisible();
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBeTruthy();
  if(width===1440||width===390)await page.screenshot({path:`../artifacts/dashboard-${width}.png`,fullPage:true});
 }
});
