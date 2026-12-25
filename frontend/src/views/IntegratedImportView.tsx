import { useState } from 'react'
import ImportView from './ImportView'
import CloudDocuments from '../documents/CloudDocuments'
import AuthWorkspace from '../auth/AuthWorkspace'
import { auth, configured } from '../auth/supabase'

/** One entry point for local folder intake and tenant-isolated cloud documents. */
export default function IntegratedImportView({ onImported }: { onImported?: () => void }) {
  const [sessionKey, setSessionKey] = useState(0)
  const [accountOpen, setAccountOpen] = useState(!auth.session)
  return <div style={{ overflowY: 'auto', maxHeight: '100%', paddingBottom: 32 }}>
    <header style={{ padding: 16, display: 'flex', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
      <strong>Import intelligent NOVA Brain</strong>
      <span>{auth.session?.user.email || 'Non connecté au cloud'}</span>
      <button type="button" className="nova-ghost" onClick={() => setAccountOpen(open => !open)}>
        {accountOpen ? 'Masquer mon espace' : 'Mon espace sécurisé'}
      </button>
      <button type="button" className="nova-ghost" onClick={() => { setSessionKey(key => key + 1); setAccountOpen(false) }}>Actualiser ma session</button>
    </header>
    {accountOpen && <div style={{ padding: 16 }}><AuthWorkspace key={sessionKey} /></div>}
    <ImportView onImported={onImported} />
    {configured && <section style={{ marginTop: 20, padding: 12 }}>
      <h2>Documents privés et classement commercial</h2>
      <p>Les documents cloud sont associés aux onglets après validation. Le stockage reste privé par entreprise.</p>
      <CloudDocuments key={sessionKey} />
    </section>}
  </div>
}
