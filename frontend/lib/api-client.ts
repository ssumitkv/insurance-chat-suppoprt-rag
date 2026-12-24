export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

const TOKEN_STORAGE_KEY = "insureai_access_token";

export class ApiError extends Error {
  status: number;
  code: string;

  constructor(message: string, status: number, code = "API_ERROR") {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

export function getAccessToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setAccessToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) {
    window.localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } else {
    window.localStorage.removeItem(TOKEN_STORAGE_KEY);
  }
}

export async function apiFetch<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getAccessToken();
  const headers = new Headers(options.headers);
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (!(options.body instanceof FormData) && options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    let code = "API_ERROR";
    try {
      const body = (await res.json()) as {
        error?: { message?: string; code?: string };
        detail?: string | Array<{ msg?: string; loc?: Array<string | number> }>;
      };
      if (typeof body.error?.message === "string" && body.error.message.trim()) {
        message = body.error.message;
      } else if (typeof body.detail === "string" && body.detail.trim()) {
        message = body.detail;
      } else if (Array.isArray(body.detail) && body.detail.length > 0) {
        const formatted = body.detail
          .map((item) => item?.msg)
          .filter((msg): msg is string => typeof msg === "string" && msg.trim().length > 0);
        if (formatted.length > 0) {
          message = formatted.join(". ");
        }
      }
      code = body.error?.code ?? code;
    } catch {
      // ignore non-JSON error bodies
    }
    throw new ApiError(message, res.status, code);
  }

  if (res.status === 204) {
    return undefined as T;
  }
  return (await res.json()) as T;
}

export async function fetchProtectedPdfBlobUrl(documentId: string, admin = false): Promise<string> {
  const token = getAccessToken();
  const prefix = admin ? "/admin/documents" : "/documents";
  const res = await fetch(`${API_BASE_URL}${prefix}/${documentId}/file`, {
    headers: token ? { Authorization: `Bearer ${token}` } : undefined,
  });
  if (!res.ok) {
    throw new ApiError("Unable to load PDF preview", res.status, "PDF_LOAD_ERROR");
  }
  const blob = await res.blob();
  return URL.createObjectURL(blob);
}
