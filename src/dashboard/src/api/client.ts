const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8080/api/v1';

// status 0 = the server did not answer
export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
  ) {
    super(`${status} ${code}`);
    this.name = 'ApiError';
  }
}

interface Options {
  method?: string;
  body?: unknown;
  token?: string;
}

export async function request<T>(path: string, options: Options = {}): Promise<T> {
  const headers: Record<string, string> = {};
  if (options.body !== undefined) headers['Content-Type'] = 'application/json';
  if (options.token) headers.Authorization = `Bearer ${options.token}`;

  let response: Response;
  try {
    response = await fetch(BASE_URL + path, {
      method: options.method ?? 'GET',
      headers,
      credentials: path.startsWith('/auth/') ? 'include' : 'omit',
      body: options.body === undefined ? undefined : JSON.stringify(options.body),
    });
  } catch {
    throw new ApiError(0, 'no_connection');
  }

  const data: unknown = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(response.status, errorCode(data));
  return data as T;
}

function errorCode(data: unknown): string {
  const code = (data as { error?: unknown } | null)?.error;
  return typeof code === 'string' ? code : 'unknown';
}
