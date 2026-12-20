import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  use: {
    baseURL: process.env.DASHBOARD_URL ?? 'http://127.0.0.1:18501',
    viewport: { width: 1600, height: 900 },
    screenshot: 'on',
    video: 'on',
    trace: 'on',
  },
  reporter: [['list'], ['allure-playwright']],
  outputDir: 'evidence/playwright-results',
});
