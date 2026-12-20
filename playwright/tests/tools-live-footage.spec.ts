import { test, expect } from '@playwright/test';
import fs from 'node:fs';

const SHOTS = 'evidence/playwright-shots';
fs.mkdirSync(SHOTS, { recursive: true });
const env: Record<string, string> = {};
for (const line of fs.readFileSync('/mnt/d/dev/langfuse-demo/.env', 'utf8').split(/\r?\n/)) {
  const s = line.trim();
  if (!s || s.startsWith('#') || !s.includes('=')) continue;
  const i = s.indexOf('=');
  env[s.slice(0, i).trim()] = s.slice(i + 1).trim().replace(/^["']|["']$/g, '');
}
const LF = env.LANGFUSE_HOST || 'http://127.0.0.1:3000';

test('tools live visual evidence footage', async ({ page }, testInfo) => {
  test.setTimeout(300000);
  const dwell = (ms = 1800) => page.waitForTimeout(ms);
  const shot = async (name: string) => {
    await page.screenshot({ path: `${SHOTS}/${name}.png`, fullPage: true });
    await testInfo.attach(name, { path: `${SHOTS}/${name}.png`, contentType: 'image/png' });
  };

  // 1. Live Streamlit evidence dashboard (real AutoGen run)
  await page.goto('http://127.0.0.1:18501/');
  await expect(page.locator('[data-testid="dashboard-ready"]')).toBeAttached({ timeout: 30000 });
  await expect(page.getByText('AutoGen Evidence & Visualization')).toBeVisible({ timeout: 30000 });
  const combo = page.getByRole('combobox', { name: 'Select run' });
  await combo.click();
  const option = page.getByRole('option', { name: 'real-autogen-sdlc' });
  if (await option.count()) await option.first().click();
  const overview = page.getByRole('tabpanel', { name: 'Overview' });
  await expect(overview.getByText('Run summary')).toBeVisible({ timeout: 30000 });
  await dwell();
  await shot('10-footage-overview');
  await page.getByRole('tab', { name: 'Conversations' }).click();
  const cpanel = page.getByRole('tabpanel', { name: 'Conversations' });
  await expect(cpanel.getByText(/planner · .* · agent_message/).first()).toBeVisible({ timeout: 20000 });
  await dwell();
  await shot('11-footage-conversations');
  await page.getByRole('tab', { name: 'Timeline' }).click();
  const tpanel = page.getByRole('tabpanel', { name: 'Timeline' });
  await expect(tpanel.getByText('run_started').first()).toBeVisible();
  await dwell();
  await shot('12-footage-timeline');
  await page.getByRole('tab', { name: 'LLM Observability' }).click();
  const opanel = page.getByRole('tabpanel', { name: 'LLM Observability' });
  const traceLink = opanel.getByRole('link', { name: 'Open Langfuse trace' });
  await expect(traceLink).toBeVisible({ timeout: 20000 });
  const traceUrl = (await traceLink.getAttribute('href')) as string;
  expect(traceUrl).toContain('/traces/');
  await dwell();
  await shot('13-footage-observability');
  await page.getByRole('tab', { name: 'Test Evidence' }).click();
  await expect(page.getByRole('tabpanel', { name: 'Test Evidence' }).getByText('pytest-results.xml')).toBeVisible();
  await dwell();
  await shot('14-footage-tests');
  await page.getByRole('tab', { name: 'Video Evidence' }).click();
  await expect(page.getByRole('tabpanel', { name: 'Video Evidence' }).getByText('Video evidence')).toBeVisible();
  await dwell();
  await shot('15-footage-video');

  // 2. Real Langfuse UI trace page
  await page.goto(LF + '/auth/sign-in', { waitUntil: 'domcontentloaded' });
  await page.locator('input[type="email"], input[name="email"]').first().fill(env.LANGFUSE_INIT_USER_EMAIL);
  await page.locator('input[name="password"]').fill(env.LANGFUSE_INIT_USER_PASSWORD);
  await page.getByRole('button', { name: /^sign in$/i }).click();
  await page.waitForTimeout(5000);
  await page.goto(traceUrl, { waitUntil: 'domcontentloaded' });
  await expect(page.getByText('autogen-sdlc-four-agent-run').first()).toBeVisible({ timeout: 20000 });
  await dwell(3000);
  await shot('16-footage-langfuse-trace');

  // 3. Real running Todo API Swagger UI
  await page.goto('http://127.0.0.1:18304/docs', { waitUntil: 'domcontentloaded' });
  await expect(page.getByText('AutoGen Evidence Platform').first()).toBeVisible({ timeout: 20000 });
  await dwell(2500);
  await shot('17-footage-api-swagger');

  // 4. Real Allure 3 report
  await page.goto('http://127.0.0.1:14130/', { waitUntil: 'domcontentloaded' });
  await expect(page.getByText('AutoGen SDLC - real visual evidence').first()).toBeVisible({ timeout: 20000 });
  await dwell(2500);
  await shot('18-footage-allure-report');
});
