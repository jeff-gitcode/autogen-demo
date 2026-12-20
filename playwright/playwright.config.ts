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
  webServer: {
    command: 'cd .. && (test -x .venv/bin/streamlit && .venv/bin/streamlit run dashboard/streamlit_app.py --server.address 127.0.0.1 --server.port 18501 --server.headless true || streamlit run dashboard/streamlit_app.py --server.address 127.0.0.1 --server.port 18501 --server.headless true)',
    url: 'http://127.0.0.1:18501/_stcore/health',
    reuseExistingServer: true,
    timeout: 60000,
  },
  outputDir: 'evidence/playwright-results',
});
