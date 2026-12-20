import { test } from '@e2e-dev/web';
import { expect } from 'e2e';

test('app opens', async ({ app, browser }) => {
  await app.open('/');
  await expect(browser.locator('body')).toBeVisible();
});

test('Swagger docs are reachable', async ({ app, browser }) => {
  await app.open('/docs');
  await expect(browser.locator('body')).toContainText('Read-only Todo + AutoGen POC');
});
