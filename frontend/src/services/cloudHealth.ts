export type CloudHealth = { state: 'online' | 'offline' | 'unconfigured'; detail: string };
const configuredUrl = (import.meta.env.VITE_API_URL as string | undefined)?.trim().replace(/\/+$/, '');
export const cloudApiUrl = configuredUrl && /^https?:\/\//.test(configuredUrl) ? configuredUrl : null;

export async function checkCloudHealth(timeoutMs = 45000): Promise<CloudHealth> {
  if (!cloudApiUrl) return { state: 'unconfigured', detail: 'VITE_API_URL absente ou invalide dans le déploiement Vercel.' };
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetch(`${cloudApiUrl}/health`, { signal: controller.signal, cache: 'no-store' });
    if (!response.ok) return { state: 'offline', detail: `API HTTP ${response.status} sur /health` };
    const data: unknown = await response.json();
    if (!data || typeof data !== 'object' || !('status' in data)) return { state: 'offline', detail: 'Réponse /health invalide' };
    return { state: 'online', detail: 'Passerelle cloud accessible ; moteur métier non vérifié.' };
  } catch (error) {
    return { state: 'offline', detail: error instanceof Error && error.name === 'AbortError' ? 'Délai de réveil Render dépassé' : 'Connexion API impossible (URL, CORS ou réseau)' };
  } finally { clearTimeout(timer); }
}
