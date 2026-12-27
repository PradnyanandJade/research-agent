import type { KeycloakInstance } from "keycloak-js";

const apiUrl = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(
  /\/$/,
  "",
);

export async function apiRequest<T>(
  path: string,
  keycloak: KeycloakInstance,
  options: RequestInit = {},
): Promise<T> {
  if (!keycloak.authenticated) {
    throw new Error("Your session has expired. Sign in again to continue.");
  }
  try {
    await keycloak.updateToken(30);
  } catch {
    throw new Error("Your session could not be refreshed. Sign in again.");
  }

  const headers = new Headers(options.headers);
  headers.set("Authorization", `Bearer ${keycloak.token}`);
  if (options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${apiUrl}${path}`, {
    ...options,
    headers,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const detail =
      typeof body?.detail === "string" ? body.detail : response.statusText;
    throw new Error(detail || `Request failed (${response.status})`);
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return response.json() as Promise<T>;
}
