import { useEffect, useState } from 'react'
import { auth } from '../auth/supabase'
import { businessTabs, linkedTabs, validateDocumentTabs, type BusinessTab } from './documentTabs'

const names: Record<BusinessTab, string> = { tarifs: 'Tarifs', fournisseurs: 'Fournisseurs', commandes: 'Commandes', 'centre-de-decision': 'Centre de décision' }
type Routing = { kind?: string; suggested_tabs?: string[]; review_required?: boolean; status?: string }
export default function DocumentClassification({ organizationId, documentId, routing }: { organizationId: string; documentId: string; routing?: Routing }) {
  const [selected, setSelected] = useState<BusinessTab[]>([])
  const [saved, setSaved] = useState<BusinessTab[]>([])
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)
  useEffect(() => {
    let active = true
    setMessage('')
    setSelected((routing?.suggested_tabs || []).filter((tab): tab is BusinessTab => businessTabs.includes(tab as BusinessTab)))
    void linkedTabs(organizationId, documentId).then(rows => {
      if (!active) return
      const tabs = rows.map(row => row.tab)
      setSaved(tabs)
      if (tabs.length) setSelected(tabs)
    }).catch(e => { if (active) setMessage(String(e)) })
    return () => { active = false }
  }, [organizationId, documentId, routing])
  async function save() {
    setBusy(true); setMessage('')
    try {
      await auth.refresh()
      const rows = await validateDocumentTabs(organizationId, documentId, selected)
      setSaved(rows.map(row => row.tab))
      setMessage('Classement enregistré. Les onglets concernés afficheront ce document après actualisation.')
    } catch (e) { setMessage(e instanceof Error ? e.message : String(e)) }
    finally { setBusy(false) }
  }
  return <section className="space-y-3 rounded border border-slate-300 bg-slate-50 p-4">
    <h3 className="font-semibold">Classement proposé par Import</h3>
    <p>Catégorie détectée : {routing?.kind || 'Indéterminée'}. Vérifie les destinations avant d'enregistrer.</p>
    <div className="grid gap-2 sm:grid-cols-2">{businessTabs.map(tab => <label key={tab} className="flex items-center gap-2"><input type="checkbox" checked={selected.includes(tab)} onChange={e => setSelected(old => e.target.checked ? [...old, tab] : old.filter(item => item !== tab))} />{names[tab]}</label>)}</div>
    <p className="text-sm">Onglets actuellement validés : {saved.map(tab => names[tab]).join(', ') || 'aucun'}.</p>
    <button type="button" disabled={busy} onClick={() => void save()} className="rounded bg-indigo-700 px-4 py-2 text-white disabled:opacity-50">{busy ? 'Enregistrement…' : 'Valider le classement'}</button>
    {message && <p role="status">{message}</p>}
  </section>
}
