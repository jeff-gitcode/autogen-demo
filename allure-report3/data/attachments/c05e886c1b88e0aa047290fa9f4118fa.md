# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: dashboard-journey.spec.ts >> evidence dashboard shows a completed AutoGen run
- Location: playwright/tests/dashboard-journey.spec.ts:3:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByText('Overview')
Expected: visible
Timeout: 5000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByText('Overview') with timeout 5000ms
  - waiting for getByText('Overview')

```

```yaml
- link "Skip to main content":
  - /url: "#stMain"
- banner:
  - img "Running..."
  - button "Stop"
  - button "Deploy"
  - button "Main menu"
- main:
  - heading "AutoGen Evidence & Visualization" [level=1]:
    - text: AutoGen Evidence & Visualization
    - link "Link to heading":
      - /url: "#auto-gen-evidence-and-visualization"
  - alert:
    - text: "ModuleNotFoundError: No module named 'src' Traceback:"
    - code: File "/mnt/d/dev/autogen-demo/dashboard/streamlit_app.py", line 14, in <module> from src.orchestration.approvals import ApprovalManager, GATES
    - button "Copy"
    - link "Ask Google":
      - /url: https://www.google.com/search?q=ModuleNotFoundError%3A%20No%20module%20named%20'src'
    - link "Ask ChatGPT":
      - /url: https://chatgpt.com/?q=ModuleNotFoundError%3A%20No%20module%20named%20'src'%0A%0AFile%20%22%2Fmnt%2Fd%2Fdev%2Fautogen-demo%2Fdashboard%2Fstreamlit_app.py%22%2C%20line%2014%2C%20in%20%3Cmodule%3E%0A%20%20%20%20from%20src.orchestration.approvals%20import%20ApprovalManager%2C%20GATES
```

# Test source

```ts
  1  | import { test, expect } from '@playwright/test';
  2  | 
  3  | test('evidence dashboard shows a completed AutoGen run', async ({ page }) => {
  4  |   await page.goto('/');
  5  |   await expect(page.locator('[data-testid="dashboard-ready"]')).toBeAttached({ timeout: 15000 });
  6  |   await expect(page.getByText('AutoGen Evidence & Visualization')).toBeVisible({ timeout: 15000 });
> 7  |   await expect(page.getByText('Overview')).toBeVisible();
     |                                            ^ Error: expect(locator).toBeVisible() failed
  8  |   await expect(page.getByText('Conversations')).toBeVisible();
  9  |   await expect(page.getByText('Timeline')).toBeVisible();
  10 |   await page.screenshot({ path: 'evidence/dashboard-overview.png', fullPage: true });
  11 | });
  12 | 
```