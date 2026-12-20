import { test, expect } from '@playwright/test';
import fs from 'node:fs';

const SHOTS = 'evidence/playwright-shots';
fs.mkdirSync(SHOTS, { recursive: true });

test('allure report footage', async ({ page }, testInfo) => {
  test.setTimeout(180000);
  const dwell = (ms = 2200) => page.waitForTimeout(ms);
  const shot = async (name: string) => {
    await page.screenshot({ path: `${SHOTS}/${name}.png`, fullPage: true });
    await testInfo.attach(name, { path: `${SHOTS}/${name}.png`, contentType: 'image/png' });
  };

  await page.goto('http://127.0.0.1:14133/', { waitUntil: 'domcontentloaded' });
  await expect(page.getByText('AutoGen SDLC - verification evidence').first()).toBeVisible({ timeout: 30000 });
  await expect(page.getByText('real-autogen-sdlc').first()).toBeVisible({ timeout: 20000 });
  await dwell(2500);
  await shot('36-allure-overview');

  await page.getByText('dashboard-journey.spec.ts').first().click();
  await dwell(1500);
  await page.getByText('AutoGen evidence dashboard - full visual evidence journey').first().click();
  await dwell(2500);
  await shot('37-allure-test-detail');

  const attachmentsTab = page.getByRole('tab', { name: /attachments/i });
  if (await attachmentsTab.count()) {
    await attachmentsTab.first().click();
    await dwell(2000);
    await shot('38-allure-attachments');
  }
});
