import { test, expect } from 'e2e';

const headers = { 'X-API-Key': process.env.APP_API_KEY ?? 'local-demo-secret' };

test('POST /api/todos is not available', async ({ request }) => {
  const response = await request.post('/api/todos', { headers, json: {} });
  expect([404, 405]).toContain(response.status);
});

test('PUT /api/todos/1 is not available', async ({ request }) => {
  const response = await request.put('/api/todos/1', { headers, json: {} });
  expect([404, 405]).toContain(response.status);
});

test('PATCH /api/todos/1 is not available', async ({ request }) => {
  const response = await request.patch('/api/todos/1', { headers, json: {} });
  expect([404, 405]).toContain(response.status);
});

test('DELETE /api/todos/1 is not available', async ({ request }) => {
  const response = await request.delete('/api/todos/1', { headers });
  expect([404, 405]).toContain(response.status);
});
