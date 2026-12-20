import { test, expect } from 'e2e';

test('GET /api/todos returns the three seeded todos', async ({ request }) => {
  const response = await request.get('/api/todos', {
    headers: { 'X-API-Key': process.env.APP_API_KEY ?? 'local-demo-secret' },
  });
  expect(response).toBeOK();
  const todos = await response.json();
  expect(todos).toHaveLength(3);
  expect(todos[0]).toEqual({ id: 1, title: 'Learn AutoGen', completed: false });
  expect(todos[1].title).toEqual('Build Todo GET API');
  expect(todos.every((todo: { completed: unknown }) => typeof todo.completed === 'boolean')).toEqual(true);
});

test('GET /api/todos rejects a missing API key', async ({ request }) => {
  const response = await request.get('/api/todos');
  expect(response.status).toEqual(401);
});
