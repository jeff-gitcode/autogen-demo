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
const ref = JSON.parse(fs.readFileSync('evidence/runs/real-autogen-sdlc/observability/trace-reference.json', 'utf8'));

test('langfuse live trace footage for AutoGen SDLC', async ({ page }, testInfo) => {
  test.setTimeout(180000);
  const dwell = (ms = 2500) => page.waitForTimeout(ms);
  const shot = async (name: string) => {
    await page.screenshot({ path: `${SHOTS}/${name}.png`, fullPage: true });
    await testInfo.attach(name, { path: `${SHOTS}/${name}.png`, contentType: 'image/png' });
  };

  await page.goto(LF + '/auth/sign-in', { waitUntil: 'domcontentloaded' });
  await page.locator('input[type="email"], input[name="email"]').first().fill(env.LANGFUSE_INIT_USER_EMAIL);
  await page.locator('input[name="password"]').fill(env.LANGFUSE_INIT_USER_PASSWORD);
  await page.getByRole('button', { name: /^sign in$/i }).click();
  await page.waitForTimeout(5000);

  await page.goto(ref.trace_url, { waitUntil: 'domcontentloaded' });
  await expect(page.getByText('AutoGen Todo API SDLC').first()).toBeVisible({ timeout: 30000 });
  await dwell(3000);
  await shot('20-langfuse-trace-overview');

  await page.getByRole('tab', { name: 'Tree' }).click();
  await dwell(3000);
  await expect(page.getByText(/planner/).first()).toBeVisible({ timeout: 20000 });
  await shot('21-langfuse-trace-tree');

  await page.getByRole('tab', { name: 'Timeline' }).click();
  await dwell(3000);
  await shot('22-langfuse-trace-timeline');

  await page.getByRole('tab', { name: 'Graph' }).click();
  await dwell(3000);
  await shot('23-langfuse-trace-graph');

  await page.getByText(/tool: pytest suite/).first().click();
  await dwell(2500);
  await shot('24-langfuse-tool-span');
});
