# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: dashboard-journey.spec.ts >> evidence dashboard shows a completed AutoGen run
- Location: playwright/tests/dashboard-journey.spec.ts:3:1

# Error details

```
Error: page.goto: net::ERR_CONNECTION_REFUSED at http://127.0.0.1:18501/
Call log:
  - navigating to "http://127.0.0.1:18501/", waiting until "load"

```

# Test source

```ts
  1  | import { test, expect } from '@playwright/test';
  2  | 
  3  | test('evidence dashboard shows a completed AutoGen run', async ({ page }) => {
> 4  |   await page.goto('/');
     |              ^ Error: page.goto: net::ERR_CONNECTION_REFUSED at http://127.0.0.1:18501/
  5  |   await expect(page.locator('[data-testid="dashboard-ready"]')).toBeAttached({ timeout: 15000 });
  6  |   await expect(page.getByText('AutoGen Evidence & Visualization')).toBeVisible({ timeout: 15000 });
  7  |   await expect(page.getByText('Select run')).toBeVisible({ timeout: 15000 });
  8  |   await expect(page.getByRole('combobox', { name: 'Select run' })).toBeVisible({ timeout: 15000 });
  9  |   await page.screenshot({ path: 'evidence/dashboard-overview.png', fullPage: true });
  10 | });
  11 | 
```