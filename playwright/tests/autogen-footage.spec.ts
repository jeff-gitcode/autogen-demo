import { test, expect } from '@playwright/test';
import fs from 'node:fs';

const SHOTS = 'evidence/playwright-shots';
fs.mkdirSync(SHOTS, { recursive: true });

test('autogen SDLC dashboard footage', async ({ page }, testInfo) => {
  test.setTimeout(180000);
  const dwell = (ms = 2200) => page.waitForTimeout(ms);
  const shot = async (name: string) => {
    await page.screenshot({ path: `${SHOTS}/${name}.png`, fullPage: true });
    await testInfo.attach(name, { path: `${SHOTS}/${name}.png`, contentType: 'image/png' });
  };

  await page.goto('http://127.0.0.1:18501/');
  await expect(page.locator('[data-testid="dashboard-ready"]')).toBeAttached({ timeout: 30000 });
  const combo = page.getByRole('combobox', { name: 'Select run' });
  await combo.click();
  const option = page.getByRole('option', { name: 'real-autogen-sdlc' });
  if (await option.count()) await option.first().click();
  const overview = page.getByRole('tabpanel', { name: 'Overview' });
  await expect(overview.getByText('Run summary')).toBeVisible({ timeout: 30000 });
  await dwell();
  await shot('32-autogen-overview');

  await page.getByRole('tab', { name: 'Conversations' }).click();
  const cpanel = page.getByRole('tabpanel', { name: 'Conversations' });
  await expect(cpanel.getByText(/planner · .* · agent_message/).first()).toBeVisible({ timeout: 20000 });
  await dwell(3000);
  await shot('33-autogen-conversations');

  await page.getByRole('tab', { name: 'Timeline' }).click();
  const tpanel = page.getByRole('tabpanel', { name: 'Timeline' });
  await expect(tpanel.getByText('run_started').first()).toBeVisible();
  await dwell(2500);
  await shot('34-autogen-timeline');

  await page.getByRole('tab', { name: 'Test Evidence' }).click();
  await expect(page.getByRole('tabpanel', { name: 'Test Evidence' }).getByText('pytest-results.xml')).toBeVisible();
  await dwell(2000);
  await shot('35-autogen-test-evidence');
});
