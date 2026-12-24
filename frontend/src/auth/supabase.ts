const url = (import.meta.env.VITE_SUPABASE_URL as string | undefined)?.replace(/\/$/, '')
const key = import.meta.env.VITE_SUPABASE_ANON_KEY as string | undefined
export const configured = Boolean(url && key)
export type Session = { access_token: string; refresh_token: string; expires_at?: number; user: { id: string; email?: string } }
let session: Session | null = null
const storageKey = 'nova.supabase.session'
try { const raw = sessionStorage.getItem(storageKey); if (raw) session = JSON.parse(raw) as Session } catch { session = null }
async function request(path: string, method = 'GET', body?: unknown, token?: string) {
  if (!url || !key) throw new Error('Supabase non configuré')
  const response = await fetch(`${url}${path}`, { method, headers: { apikey: key, Authorization: `Bearer ${token || key}`, 'Content-Type': 'application/json' }, body: body === undefined ? undefined : JSON.stringify(body) })
  const data = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(data.msg || data.error_description || data.message || data.error || `Erreur HTTP ${response.status}`)
  return data
}
function save(value: Session | null) { session = value; if (value) sessionStorage.setItem(storageKey, JSON.stringify(value)); else sessionStorage.removeItem(storageKey) }
export const auth = {
  get session() { return session },
  async signUp(email: string, password: string) { return request('/auth/v1/signup', 'POST', { email, password }) },
  async signIn(email: string, password: string) { const data = await request('/auth/v1/token?grant_type=password', 'POST', { email, password }); save(data as Session); return data },
  async refresh() { if (!session?.refresh_token) return null; try { const data = await request('/auth/v1/token?grant_type=refresh_token', 'POST', { refresh_token: session.refresh_token }); save(data as Session); return data } catch { save(null); return null } },
  async signOut() { if (session) { try { await request('/auth/v1/logout', 'POST', {}, session.access_token) } catch { /* local signout always */ } } save(null) },
  async rpc<T>(name: string, args: Record<string, unknown>): Promise<T> { if (!session) throw new Error('Connexion requise'); return request(`/rest/v1/rpc/${name}`, 'POST', args, session.access_token) as Promise<T> },
  async table<T>(name: string, query: string): Promise<T> { if (!session) throw new Error('Connexion requise'); return request(`/rest/v1/${name}?${query}`, 'GET', undefined, session.access_token) as Promise<T> },
}
