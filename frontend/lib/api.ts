type ApiFetchOptions = RequestInit & {
  // Use this for /auth/login and /auth/register
  skipAuth?: boolean;
};

function getApiBaseUrl() {
  // FIX: if env missing, fallback to local backend
  const envUrl = process.env.NEXT_PUBLIC_API_BASE_URL;
  return envUrl && envUrl.trim().length > 0 ? envUrl : "http://127.0.0.1:8000";
}

export async function apiFetch(path: string, options: ApiFetchOptions = {}) {
  const baseUrl = getApiBaseUrl();

  const headers = new Headers(options.headers || {});
  headers.set("Content-Type", "application/json");

  // Attach token unless skipAuth = true
  if (!options.skipAuth && typeof window !== "undefined") {
    const token = localStorage.getItem("token");
    if (token) headers.set("Authorization", `Bearer ${token}`);
  }

  const url = `${baseUrl}${path.startsWith("/") ? path : `/${path}`}`;

  const res = await fetch(url, {
    ...options,
    headers,
  });

  // If token is invalid/expired, force re-login
  if (res.status === 401 && typeof window !== "undefined") {
    localStorage.removeItem("token");
  }

  let data: any = null;
  const text = await res.text();
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }

  if (!res.ok) {
    const message =
      (data && (data.detail || data.message)) ||
      (typeof data === "string" ? data : "Request failed");
    throw new Error(message);
  }

  return data;
}
