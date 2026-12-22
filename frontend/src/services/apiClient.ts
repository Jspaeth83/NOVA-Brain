import { trackLoading } from "./loadingTracker";

const RAW_API_URL = import.meta.env.VITE_API_URL;
export const API_URL: string = RAW_API_URL
  ? String(RAW_API_URL).replace(/\/+$/, "")
  : "/api";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  return trackLoading((async () => {
    const response = await fetch(`${API_URL}${path}`, options);
    if (!response.ok) throw new Error(`NOVA API ${path} (${response.status})`);
    return (await response.json()) as T;
  })(), options?.method === "POST" || options?.method === "DELETE" ? "Traitement en cours" : "Chargement des données");
}

export function apiGet<T>(path: string): Promise<T> {
  return request<T>(path);
}

export function apiPost<T>(path: string, body: unknown): Promise<T> {
  return request<T>(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export function apiDelete<T>(path: string, body: unknown): Promise<T> {
  return request<T>(path, {
    method: "DELETE",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}
