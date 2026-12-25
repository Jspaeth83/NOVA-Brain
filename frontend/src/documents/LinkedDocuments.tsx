import { useEffect, useState } from 'react'
import { auth, configured } from '../auth/supabase'
import { linkedTabs, type BusinessTab } from './documentTabs'

type Org = { id: string; name: string }
type Doc = { id: string; original_name: string; organization_id: string }
const labels: Record<BusinessTab, string> = { tarifs: 'Tarifs', fournisseurs: 'Fournisseurs', commandes: 'Commandes', 'centre-de-decision': 'Centre de décision' }
export default function LinkedDocuments({ tab }: { tab: BusinessTab }) {
  const [items, setItems] = useState<Doc[]>([])
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  useEffect(() => {
    let active = true
    async function load() {
      if (!configured || !auth.session) return
      setLoading(true)
      try {
        await auth.refresh()
        if (!auth.session) throw new Error('Session expirée')
        const orgs = await auth.table<Org[]>('nova_organizations', 'select=id,name')
        const docs = await Promise.all(orgs.map(async org => {
          const links = (await linkedTabs(org.id)).filter(link => link.tab === tab)
          if (!links.length) return [] as Doc[]
          const ids = links.map(link => link.document_id)
          return auth.table<Doc[]>('nova_documents', `select=id,original_name,organization_id&organization_id=eq.${encodeURIComponent(org.id)}&id=in.(${ids.join(',')})`)
        }))
        if (active) setItems(docs.flat())
      } catch (e) { if (active) setError(e instanceof Error ? e.message : String(e)) }
      finally { if (active) setLoading(false) }
    }
    void load()
    return () => { active = false }
  }, [tab])
  return <section style={{ marginTop: 16, padding: 16, border: '1px solid #94a3b855', borderRadius: 12 }}>
    <h3>Documents cloud validés : {labels[tab]}</h3>
    {!configured || !auth.session ? <p>Connecte-toi dans l'espace sécurisé pour voir les documents privés.</p> : loading ? <p>Chargement…</p> : error ? <p role="alert">{error}</p> : items.length ? <ul>{items.map(doc => <li key={doc.id}>{doc.original_name} <a href="/documents-cloud">Consulter dans Documents privés</a></li>)}</ul> : <p>Aucun document classé dans cet onglet.</p>}
  </section>
}
