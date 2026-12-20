import { test, expect } from '@playwright/test';

test('evidence dashboard shows a completed AutoGen run', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByText('AutoGen Evidence & Visualization')).toBeVisible();
  await expect(page.getByText('Overview')).toBeVisible();
  await expect(page.getByText('Conversations')).toBeVisible();
  await expect(page.getByText('Timeline')).toBeVisible();
  await page.screenshot({ path: 'evidence/dashboard-overview.png', fullPage: true });
});
