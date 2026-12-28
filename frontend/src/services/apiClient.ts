import { trackLoading } from "./loadingTracker";

const RAW_API_URL = import.meta.env.VITE_API_URL;
export const API_URL: string = RAW_API_URL
  ? String(RAW_API_URL).replace(/\/+$/, "")
  : "/api";

const isDesktop = typeof window !== "undefined" && "__TAURI_INTERNALS__" in window;
const isCloudGateway = !isDesktop && /^https?:\/\//i.test(API_URL);
const cloudRoutes = ["/health", "/ready", "/api/cloud/"];

function routeIsCloudSupported(path: string) {
  return cloudRoutes.some(prefix => path === prefix || (prefix.endsWith("/") && path.startsWith(prefix)));
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  // The current Render gateway is not the legacy local business backend.
  // Never send unauthenticated business mutations to it by accident.
  if (isCloudGateway && !routeIsCloudSupported(path)) {
    throw new Error(`Module non disponible dans le cloud : ${path}. Le moteur métier sécurisé n'est pas encore déployé.`);
  }
  return trackLoading((async () => {
    let response: Response;
    try {
      response = await fetch(`${API_URL}${path}`, options);
    } catch {
      throw new Error(`Connexion impossible à l'API (${path}). Vérifier l'URL, le réseau et CORS.`);
    }
    if (!response.ok) {
      throw new Error(`NOVA API ${path} : HTTP ${response.status}${response.status === 404 ? ' (route absente)' : ''}`);
    }
    try { return (await response.json()) as T; }
    catch { throw new Error(`Réponse JSON invalide pour ${path}`); }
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
