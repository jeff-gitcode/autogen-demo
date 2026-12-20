import { expect } from 'e2e';
import { test } from '@e2e-dev/web';

test.describe('AutoGen evidence user journey', () => {
  test('records the live agent evidence dashboard', async ({ app, screen }) => {
    await app.open('/');
    await expect(screen.getByRole('heading', { name: 'AutoGen Evidence & Visualization' })).toBeVisible();

    const runSelector = screen.getByRole('combobox', { name: 'Select run' });
    await runSelector.waitFor();
    const selectedRun = await runSelector.inputValue();
    expect(selectedRun.length).toBeGreaterThan(0);

    await expect(screen.getByText('Overview')).toBeVisible();
    await expect(screen.getByText('Conversations')).toBeVisible();
    await expect(screen.getByText('Timeline')).toBeVisible();
    await expect(screen.getByText('LLM Observability')).toBeVisible();
    await expect(screen.getByText('Test Evidence')).toBeVisible();
    await expect(screen.getByText('Video Evidence')).toBeVisible();
    await expect(screen.getByText('Approval gates (G1–G4)')).toBeVisible();
  });
});
