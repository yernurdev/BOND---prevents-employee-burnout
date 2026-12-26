import { expect, it, vi } from 'vitest';
import { ApiError, request } from './client';

function stubFetch(answer: Response | Error) {
  const fetch = vi.fn(() =>
    answer instanceof Error ? Promise.reject(answer) : Promise.resolve(answer),
  );
  vi.stubGlobal('fetch', fetch);
  return fetch;
}

it('sends the token and the body', async () => {
  const fetch = stubFetch(Response.json({ ok: true }));
  await expect(request('/x', { method: 'POST', body: { a: 1 }, token: 't' })).resolves.toEqual({
    ok: true,
  });
  expect(fetch).toHaveBeenCalledWith(expect.stringMatching(/\/x$/), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: 'Bearer t' },
    credentials: 'omit',
    body: '{"a":1}',
  });
});

it.each([
  [Response.json({ error: 'unauthorized' }, { status: 401 }), new ApiError(401, 'unauthorized')],
  [new Response('<html>', { status: 502 }), new ApiError(502, 'unknown')],
  [new TypeError('Failed to fetch'), new ApiError(0, 'no_connection')],
])('turns a failure into an ApiError', async (answer, error) => {
  stubFetch(answer);
  await expect(request('/x')).rejects.toEqual(error);
});
