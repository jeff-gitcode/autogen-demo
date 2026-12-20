import { test, expect } from '@playwright/test';

test('evidence dashboard shows a completed AutoGen run', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('[data-testid="dashboard-ready"]')).toBeAttached({ timeout: 15000 });
  await expect(page.getByText('AutoGen Evidence & Visualization')).toBeVisible({ timeout: 15000 });
  await expect(page.getByText('Select run')).toBeVisible({ timeout: 15000 });
  await expect(page.getByRole('combobox', { name: 'Select run' })).toBeVisible({ timeout: 15000 });
  await page.screenshot({ path: 'evidence/dashboard-overview.png', fullPage: true });
});
