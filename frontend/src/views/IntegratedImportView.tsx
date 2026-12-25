import { useEffect, useState } from 'react'
import ImportView from './ImportView'
import CloudDocuments from '../documents/CloudDocuments'
import AuthWorkspace from '../auth/AuthWorkspace'
import { auth, configured } from '../auth/supabase'

const cloudApi = (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/$/, '')
const isDesktop = typeof window !== 'undefined' && '__TAURI_INTERNALS__' in window

/** Single in-app entry point; do not send browser uploads to unprotected local-only routes. */
export default function IntegratedImportView({ onImported }: { onImported?: () => void }) {
  const [sessionKey, setSessionKey] = useState(0)
  const [accountOpen, setAccountOpen] = useState(!auth.session)
  const [backend, setBackend] = useState<'checking' | 'online' | 'offline'>('checking')
  useEffect(() => {
    let active = true
    const controller = new AbortController()
    const timeout = setTimeout(() => controller.abort(), 12000)
    async function check() {
      if (!cloudApi) { if (active) setBackend('offline'); return }
      try {
        const response = await fetch(`${cloudApi}/health`, { signal: controller.signal })
        if (active) setBackend(response.ok ? 'online' : 'offline')
      } catch { if (active) setBackend('offline') }
    }
    void check()
    return () => { active = false; clearTimeout(timeout); controller.abort() }
  }, [sessionKey])
  return <div style={{ overflowY: 'auto', maxHeight: '100%', paddingBottom: 32 }}>
    <header style={{ padding: 16, display: 'flex', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
      <strong>Import intelligent NOVA Brain</strong>
      <span>{auth.session?.user.email || 'Non connecté au cloud'}</span>
      <button type="button" className="nova-ghost" onClick={() => setAccountOpen(open => !open)}>{accountOpen ? 'Masquer mon espace' : 'Mon espace sécurisé'}</button>
      <button type="button" className="nova-ghost" onClick={() => { setSessionKey(key => key + 1); setAccountOpen(false) }}>Actualiser ma session</button>
      <span role="status">Passerelle cloud : {backend === 'checking' ? 'vérification…' : backend === 'online' ? 'en ligne' : 'indisponible'}</span>
    </header>
    {accountOpen && <div style={{ padding: 16 }}><AuthWorkspace key={sessionKey} /></div>}
    {isDesktop ? <ImportView onImported={onImported} /> : <p style={{ padding: '8px 16px' }}>Import navigateur : utilise le stockage privé ci-dessous. L'import de dossiers via le moteur local reste disponible dans l'application de bureau ; son équivalent cloud nécessite encore un traitement sécurisé.</p>}
    {configured && <section style={{ marginTop: 20, padding: 12 }}>
      <h2>Documents privés et classement commercial</h2>
      <p>Les documents cloud sont associés aux onglets après validation. Le stockage reste privé par entreprise.</p>
      <CloudDocuments key={sessionKey} />
    </section>}
  </div>
}
