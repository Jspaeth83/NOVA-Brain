/*
 * Client HTTP de NOVA.
 *
 * UNE SEULE ADRESSE, ET ELLE EST RELATIVE.
 *
 * Les appels passent par /api, que Vite redirige vers le backend
 * en developpement (voir vite.config.ts). L'adresse absolue
 * n'apparait plus ici : le jour ou le port change, ou quand
 * l'application est empaquetee dans Tauri, il n'y a rien a
 * modifier dans les services.
 *
 * EN PRODUCTION Tauri, l'interface est servie par Tauri lui-meme
 * et le backend tourne sur la machine : la variable
 * VITE_API_URL permet alors de fixer l'adresse absolue, sans
 * toucher au code.
 */

const RAW_API_URL = import.meta.env.VITE_API_URL;

export const API_URL: string = RAW_API_URL
  ? String(RAW_API_URL).replace(/\/+$/, "")
  : "/api";

export async function apiGet<T>(
  path: string,
): Promise<T> {
  const response = await fetch(
    `${API_URL}${path}`,
  );

  if (!response.ok) {
    throw new Error(
      `NOVA API ${path} (${response.status})`,
    );
  }

  return (await response.json()) as T;
}

export async function apiPost<T>(
  path: string,
  body: unknown,
): Promise<T> {
  const response = await fetch(
    `${API_URL}${path}`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(body),
    },
  );

  if (!response.ok) {
    throw new Error(
      `NOVA API ${path} (${response.status})`,
    );
  }

  return (await response.json()) as T;
}
