import { test, expect } from 'e2e';

const headers = { 'X-API-Key': process.env.APP_API_KEY ?? 'local-demo-secret' };

test.describe('agent endpoint journey', () => {
  test('rejects a missing API key', async ({ request }) => {
    const response = await request.post('/agent/ask', { json: { message: 'Which todos are incomplete?' } });
    expect(response.status).toEqual(401);
  });

  test('rejects an empty message', async ({ request }) => {
    const response = await request.post('/agent/ask', { headers, json: { message: '' } });
    expect(response.status).toEqual(422);
  });

  test('rejects an overlong message', async ({ request }) => {
    const response = await request.post('/agent/ask', { headers, json: { message: 'x'.repeat(501) } });
    expect(response.status).toEqual(422);
  });

  test('returns a safe 502 without a configured OpenAI key', async ({ request }) => {
    const response = await request.post('/agent/ask', { headers, json: { message: 'Show todos' } });
    expect(response.status).toEqual(502);
    const body = await response.json();
    expect(body).toEqual({ detail: 'Agent failed; check server logs' });
  });
});
