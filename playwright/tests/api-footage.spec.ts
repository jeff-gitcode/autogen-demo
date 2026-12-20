import { test, expect } from '@playwright/test';
import fs from 'node:fs';

const SHOTS = 'evidence/playwright-shots';
fs.mkdirSync(SHOTS, { recursive: true });

test('todo API live Swagger footage', async ({ page }, testInfo) => {
  test.setTimeout(180000);
  const shot = async (name: string) => {
    await page.screenshot({ path: `${SHOTS}/${name}.png`, fullPage: true });
    await testInfo.attach(name, { path: `${SHOTS}/${name}.png`, contentType: 'image/png' });
  };

  await page.goto('http://127.0.0.1:18304/docs', { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(2500);
  await shot('30-api-swagger-overview');

  const op = page.locator('.opblock').filter({ hasText: '/todos' }).first();
  await op.click();
  await page.waitForTimeout(1200);
  await page.getByRole('button', { name: 'Try it out' }).click();
  await page.waitForTimeout(800);
  await page.getByRole('button', { name: 'Execute' }).click();
  await expect(page.getByText('Response body').first()).toBeVisible({ timeout: 20000 });
  await expect(page.getByText('Design agent workflow').first()).toBeVisible({ timeout: 20000 });
  await page.waitForTimeout(2500);
  await shot('31-api-todos-response-200');
});
