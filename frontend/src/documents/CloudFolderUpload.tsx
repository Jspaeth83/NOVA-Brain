import { useEffect, useRef, useState } from 'react'
import { auth, configured } from '../auth/supabase'

type Org = { id: string; name: string }
const base = (import.meta.env.VITE_SUPABASE_URL as string | undefined)?.replace(/\/$/, '')
const key = import.meta.env.VITE_SUPABASE_ANON_KEY as string | undefined
const allowed = new Set(['pdf', 'xlsx', 'xls', 'docx', 'doc', 'csv', 'txt'])
const maxBytes = 25 * 1024 * 1024
const safe = (s: string) => s.normalize('NFKD').replace(/[^a-zA-Z0-9._-]/g, '_').slice(0, 120) || 'document'

export default function CloudFolderUpload({ onComplete }: { onComplete?: () => void }) {
  const picker = useRef<HTMLInputElement>(null)
  const [orgs, setOrgs] = useState<Org[]>([])
  const [org, setOrg] = useState('')
  const [files, setFiles] = useState<File[]>([])
  const [busy, setBusy] = useState(false)
  const [progress, setProgress] = useState('')
  useEffect(() => {
    picker.current?.setAttribute('webkitdirectory', '')
    picker.current?.setAttribute('directory', '')
    if (!auth.session) return
    void auth.table<Org[]>('nova_organizations', 'select=id,name&order=name.asc').then(list => { setOrgs(list); setOrg(list[0]?.id || '') }).catch(e => setProgress(String(e)))
  }, [])
  async function upload() {
    if (!org || !files.length || !base || !key || !auth.session) return
    setBusy(true)
    let success = 0
    const errors: string[] = []
    try {
      await auth.refresh()
      if (!auth.session) throw new Error('Session expirée')
      const token = auth.session.access_token
      for (const file of files) {
        const relative = (file as File & { webkitRelativePath?: string }).webkitRelativePath || file.name
        const ext = file.name.split('.').pop()?.toLowerCase() || ''
        if (!allowed.has(ext) || file.size < 1 || file.size > maxBytes) { errors.push(`${relative} : format ou taille non autorisé`); continue }
        const id = crypto.randomUUID()
        const segments = relative.split('/').filter(Boolean).map(safe)
        const path = `${org}/${id}/${segments.join('/')}`
        setProgress(`${success + errors.length + 1}/${files.length} : ${relative}`)
        try {
          const response = await fetch(`${base}/storage/v1/object/nova-documents/${path}`, {
            method: 'POST', headers: { apikey: key, Authorization: `Bearer ${token}`, 'Content-Type': 'application/octet-stream', 'x-upsert': 'false' }, body: file,
          })
          if (!response.ok) throw new Error(`Stockage HTTP ${response.status}`)
          try {
            await auth.rpc('nova_document_register', { p_id: id, p_org: org, p_path: path, p_name: relative, p_mime: file.type || null, p_size: file.size })
          } catch (error) {
            await fetch(`${base}/storage/v1/object/nova-documents/${path}`, { method: 'DELETE', headers: { apikey: key, Authorization: `Bearer ${token}` } }).catch(() => {})
            throw error
          }
          success++
        } catch (error) { errors.push(`${relative} : ${error instanceof Error ? error.message : String(error)}`) }
      }
      setProgress(`${success} document(s) enregistré(s) sur ${files.length}.${errors.length ? ` Échecs : ${errors.slice(0, 3).join(' ; ')}` : ''} Le classement et l'analyse restent à valider.`)
      if (success) onComplete?.()
      setFiles([])
      if (picker.current) picker.current.value = ''
    } catch (error) { setProgress(error instanceof Error ? error.message : String(error)) }
    finally { setBusy(false) }
  }
  if (!configured || !auth.session) return null
  return <section className="rounded-xl border border-slate-300 bg-slate-100 p-4 text-slate-900">
    <h3 className="text-lg font-semibold">Importer un dossier dans mon espace privé</h3>
    <p className="text-sm">Les sous-dossiers sont conservés dans le chemin documentaire. Aucun tarif n'est enregistré automatiquement.</p>
    <label className="block">Entreprise<select value={org} onChange={e => setOrg(e.target.value)} className="block w-full rounded border p-2">{orgs.map(o => <option key={o.id} value={o.id}>{o.name}</option>)}</select></label>
    <input ref={picker} type="file" multiple onChange={e => setFiles(Array.from(e.target.files || []))} aria-label="Choisir un dossier" className="my-3 block w-full" />
    <button type="button" disabled={busy || !org || !files.length} onClick={() => void upload()} className="rounded bg-sky-700 px-4 py-2 text-white disabled:opacity-50">{busy ? 'Import en cours…' : `Importer ${files.length} fichier(s)`}</button>
    {progress && <p role="status" className="mt-3 break-words">{progress}</p>}
  </section>
}
