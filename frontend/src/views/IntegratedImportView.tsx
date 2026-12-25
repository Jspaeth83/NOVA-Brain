import { useEffect, useState } from 'react'
import ImportView from './ImportView'
import CloudDocuments from '../documents/CloudDocuments'
import CloudFolderUpload from '../documents/CloudFolderUpload'
import AuthWorkspace from '../auth/AuthWorkspace'
import { auth, configured } from '../auth/supabase'
import { checkCloudHealth, type CloudHealth } from '../services/cloudHealth'

const isDesktop = typeof window !== 'undefined' && '__TAURI_INTERNALS__' in window

export default function IntegratedImportView({ onImported }: { onImported?: () => void }) {
  const [sessionKey, setSessionKey] = useState(0)
  const [documentsKey, setDocumentsKey] = useState(0)
  const [accountOpen, setAccountOpen] = useState(!auth.session)
  const [backend, setBackend] = useState<CloudHealth | null>(null)
  useEffect(() => {
    let active = true
    setBackend(null)
    void checkCloudHealth().then(result => { if (active) setBackend(result) })
    return () => { active = false }
  }, [sessionKey])
  return <div style={{ overflowY: 'auto', maxHeight: '100%', paddingBottom: 32 }}>
    <header style={{ padding: 16, display: 'flex', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
      <strong>Import intelligent NOVA Brain</strong>
      <span>{auth.session?.user.email || 'Non connecté au cloud'}</span>
      <button type="button" className="nova-ghost" onClick={() => setAccountOpen(open => !open)}>{accountOpen ? 'Masquer mon espace' : 'Mon espace sécurisé'}</button>
      <button type="button" className="nova-ghost" onClick={() => { setSessionKey(k => k + 1); setDocumentsKey(k => k + 1); setAccountOpen(false) }}>Actualiser ma session</button>
      <span role="status">Passerelle cloud : {backend === null ? 'vérification…' : backend.state === 'online' ? 'en ligne' : backend.state === 'unconfigured' ? 'non configurée' : 'indisponible'}</span>
    </header>
    {backend && backend.state !== 'online' && <p role="alert" style={{ padding: '0 16px', color: '#b45309' }}>{backend.detail}</p>}
    {accountOpen && <div style={{ padding: 16 }}><AuthWorkspace key={sessionKey} /></div>}
    {isDesktop && <ImportView onImported={onImported} />}
    {configured && <section style={{ marginTop: 20, padding: 12 }}>
      <h2>Documents privés et classement commercial</h2>
      <p>Les documents sont conservés par entreprise. L'analyse et le classement doivent être validés avant intégration commerciale.</p>
      {!isDesktop && <CloudFolderUpload key={`folder-${sessionKey}`} onComplete={() => setDocumentsKey(k => k + 1)} />}
      <CloudDocuments key={`documents-${sessionKey}-${documentsKey}`} />
    </section>}
  </div>
}
