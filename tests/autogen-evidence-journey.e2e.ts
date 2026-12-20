import { expect } from 'e2e';
import { test } from '@e2e-dev/web';

const dwell = async (browser: any, ms: number) => {
  const start = await browser.evaluate(() => Date.now());
  await expect.poll(() => browser.evaluate(() => Date.now()), { timeout: ms + 5000 })
    .toBeGreaterThan(start + ms);
};

test.describe('AutoGen evidence user journey', () => {
  test('walks the full SDLC audit evidence dashboard', async ({ app, screen, browser }) => {
    await app.open('/');
    await expect(screen.getByRole('heading', { name: 'AutoGen Evidence & Visualization' })).toBeVisible();

    const runSelector = screen.getByRole('combobox', { name: 'Select run' });
    await runSelector.waitFor();
    await runSelector.fill('sdlc-audit-rich');
    await expect(screen.getByText('sdlc-audit-rich')).toBeVisible({ timeout: 4000 });

    await dwell(browser, 1200);
    await screen.getByText('Conversations').tap();
    await expect(screen.getByText('planner')).toHaveCount(4, { timeout: 4000 });
    await dwell(browser, 1200);
    await screen.getByText('Timeline').tap();
    await expect(screen.getByText('1 2026-12-20T09:08:59.552323+00:00 — system/run_started')).toBeVisible({ timeout: 4000 });
    await dwell(browser, 1200);
    await screen.getByText('LLM Observability').tap();
    await expect(screen.getByText('Langfuse trace link appears when LANGFUSE_HOST is configured.')).toBeVisible({ timeout: 4000 });
    await dwell(browser, 1200);
    await screen.getByText('Test Evidence').tap();
    await expect(screen.getByText("API, integration and browser test evidence is written to the run's tests/ folder.")).toBeVisible({ timeout: 4000 });
    await dwell(browser, 1200);
    await screen.getByText('Video Evidence').tap();
    await expect(screen.getByText('Videos: 1')).toBeVisible({ timeout: 4000 });
    await dwell(browser, 1200);
  });
});
