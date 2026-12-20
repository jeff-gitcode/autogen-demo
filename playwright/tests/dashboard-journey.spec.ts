import { test, expect } from '@playwright/test';
import fs from 'node:fs';

const SHOTS = 'evidence/playwright-shots';
fs.mkdirSync(SHOTS, { recursive: true });
const dwell = (page: any, ms = 1500) => page.waitForTimeout(ms);
const attachShot = async (testInfo: any, name: string) => {
  await testInfo.attach(name, { path: `${SHOTS}/${name}.png`, contentType: 'image/png' });
};

test('AutoGen evidence dashboard - full visual evidence journey', async ({ page }, testInfo) => {
  test.setTimeout(180000);

  await test.step('open dashboard and select the real AutoGen execution', async () => {
    await page.goto('/');
    await expect(page.locator('[data-testid="dashboard-ready"]')).toBeAttached({ timeout: 30000 });
    await expect(page.getByText('AutoGen Evidence & Visualization')).toBeVisible({ timeout: 30000 });
    const combo = page.getByRole('combobox', { name: 'Select run' });
    await expect(combo).toBeVisible({ timeout: 30000 });
    await combo.click();
    const option = page.getByRole('option', { name: 'real-autogen-sdlc' });
    if (await option.count()) await option.first().click();
    const overview = page.getByRole('tabpanel', { name: 'Overview' });
    await expect(overview.getByText('Run summary')).toBeVisible({ timeout: 30000 });
    await expect(overview.getByText('real-autogen-sdlc').first()).toBeVisible();
    await dwell(page);
    await page.screenshot({ path: `${SHOTS}/01-overview.png`, fullPage: true });
    await attachShot(testInfo, '01-overview');
  });

  await test.step('show agent collaboration messages', async () => {
    await page.getByRole('tab', { name: 'Conversations' }).click();
    const panel = page.getByRole('tabpanel', { name: 'Conversations' });
    await expect(panel.getByText(/planner · .* · agent_message/).first()).toBeVisible({ timeout: 20000 });
    await expect(panel.getByText(/developer · .* · agent_message/).first()).toBeVisible();
    await expect(panel.getByText(/reviewer · .* · agent_message/).first()).toBeVisible();
    await expect(panel.getByText(/user · .* · agent_message/).first()).toBeVisible();
    await dwell(page);
    await page.screenshot({ path: `${SHOTS}/02-conversations.png`, fullPage: true });
    await attachShot(testInfo, '02-conversations');
  });

  await test.step('inspect execution timeline', async () => {
    await page.getByRole('tab', { name: 'Timeline' }).click();
    const panel = page.getByRole('tabpanel', { name: 'Timeline' });
    await expect(panel.getByText('Execution timeline')).toBeVisible({ timeout: 20000 });
    await expect(panel.getByText('run_started').first()).toBeVisible();
    await expect(panel.getByText('planner').first()).toBeVisible();
    await expect(panel.getByText('reviewer').first()).toBeVisible();
    await dwell(page);
    await page.screenshot({ path: `${SHOTS}/03-timeline.png`, fullPage: true });
    await attachShot(testInfo, '03-timeline');
  });

  await test.step('access the real Langfuse trace', async () => {
    await page.getByRole('tab', { name: 'LLM Observability' }).click();
    const panel = page.getByRole('tabpanel', { name: 'LLM Observability' });
    await expect(panel.getByText('LLM observability')).toBeVisible({ timeout: 20000 });
    await expect(panel.getByText('Langfuse trace:')).toBeVisible();
    const link = panel.getByRole('link', { name: 'Open Langfuse trace' });
    await expect(link).toBeVisible();
    const href = await link.getAttribute('href');
    expect(href).toContain('/traces/');
    console.log('Langfuse trace URL:', href);
    await dwell(page);
    await page.screenshot({ path: `${SHOTS}/04-observability.png`, fullPage: true });
    await attachShot(testInfo, '04-observability');
  });

  await test.step('show real API test results', async () => {
    await page.getByRole('tab', { name: 'Test Evidence' }).click();
    const panel = page.getByRole('tabpanel', { name: 'Test Evidence' });
    await expect(panel.getByText('Test evidence')).toBeVisible({ timeout: 20000 });
    await expect(panel.getByText('pytest-results.xml')).toBeVisible();
    await expect(panel.getByText('46 passed')).toBeVisible();
    await dwell(page);
    await page.screenshot({ path: `${SHOTS}/05-tests.png`, fullPage: true });
    await attachShot(testInfo, '05-tests');
  });

  await test.step('view evidence summary and video', async () => {
    await page.getByRole('tab', { name: 'Video Evidence' }).click();
    const panel = page.getByRole('tabpanel', { name: 'Video Evidence' });
    await expect(panel.getByText('Video evidence')).toBeVisible({ timeout: 20000 });
    await expect(panel.getByText('Videos:').first()).toBeVisible();
    await dwell(page);
    await page.screenshot({ path: `${SHOTS}/06-video-evidence.png`, fullPage: true });
    await attachShot(testInfo, '06-video-evidence');
    await testInfo.attach('07-api-swagger', { path: `${SHOTS}/07-api-swagger.png`, contentType: 'image/png' });
    await testInfo.attach('08-langfuse-trace', { path: `${SHOTS}/08-langfuse-trace.png`, contentType: 'image/png' });
  });
});
