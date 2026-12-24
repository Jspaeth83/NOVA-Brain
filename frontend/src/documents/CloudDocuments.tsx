import { useEffect, useState, type FormEvent } from 'react'
import { auth, configured } from '../auth/supabase'

type Org = { id: string; name: string }
type Document = { id: string; organization_id: string; original_name: string; object_path: string; created_at: string }
const base = (import.meta.env.VITE_SUPABASE_URL as string | undefined)?.replace(/\/$/, '')
const key = import.meta.env.VITE_SUPABASE_ANON_KEY as string | undefined
const maxBytes = 25 * 1024 * 1024
const allowed = new Set(['pdf','xlsx','xls','docx','doc','csv','txt'])
function safeName(name: string) { return name.normalize('NFKD').replace(/[^a-zA-Z0-9._-]/g,'_').slice(-150) || 'document' }
async function storage(path: string, method: string, token: string, body?: Blob) {
 if (!base || !key) throw new Error('Configuration Supabase manquante')
 const response = await fetch(`${base}/storage/v1/object/${path}`, {method,headers:{apikey:key,Authorization:`Bearer ${token}`,...(body?{'Content-Type':'application/octet-stream','x-upsert':'false'}:{})},body})
 if (!response.ok) {const text=await response.text();throw new Error(`Stockage ${response.status}: ${text.slice(0,250)}`)}
 return response
}
export default function CloudDocuments(){
 const [orgs,setOrgs]=useState<Org[]>([]);const [org,setOrg]=useState('');const [docs,setDocs]=useState<Document[]>([]);const [file,setFile]=useState<File|null>(null);const [message,setMessage]=useState('');const [busy,setBusy]=useState(false)
 const session=auth.session
 async function loadDocs(id:string){if(!id)return;setDocs(await auth.table<Document[]>('nova_documents',`select=id,organization_id,original_name,object_path,created_at&organization_id=eq.${encodeURIComponent(id)}&order=created_at.desc&limit=100`))}
 useEffect(()=>{let active=true;(async()=>{if(!auth.session)return;await auth.refresh();if(!active)return;const list=await auth.table<Org[]>('nova_organizations','select=id,name&order=name.asc');if(active){setOrgs(list);setOrg(list[0]?.id||'')}})().catch(e=>setMessage(String(e)));return()=>{active=false}},[])
 useEffect(()=>{loadDocs(org).catch(e=>setMessage(String(e)))},[org])
 async function upload(e:FormEvent){e.preventDefault();if(!file||!org||!auth.session)return;setBusy(true);setMessage('');let path='';try{
  if(file.size===0||file.size>maxBytes)throw new Error('Fichier vide ou supérieur à 25 Mo')
  const extension=file.name.split('.').pop()?.toLowerCase()||'';if(!allowed.has(extension))throw new Error('Format non autorisé')
  await auth.refresh();const current=auth.session;if(!current)throw new Error('Session expirée')
  const id=crypto.randomUUID();path=`${org}/${id}/${safeName(file.name)}`
  await storage(`nova-documents/${path}`,'POST',current.access_token,file)
  try {await auth.rpc('nova_document_register',{p_id:id,p_org:org,p_path:path,p_name:file.name,p_mime:file.type||null,p_size:file.size})}
  catch(error){await storage(`nova-documents/${path}`,'DELETE',current.access_token).catch(()=>{});throw error}
  setFile(null);const input=document.getElementById('nova-document-input') as HTMLInputElement|null;if(input)input.value='';await loadDocs(org);setMessage('Document enregistré dans le stockage privé.')
 }catch(error){setMessage(error instanceof Error?error.message:String(error))}finally{setBusy(false)}}
 async function download(doc:Document){setBusy(true);setMessage('');try{await auth.refresh();if(!auth.session)throw new Error('Session expirée');const response=await storage(`nova-documents/${doc.object_path}`,'GET',auth.session.access_token);const blob=await response.blob();const objectUrl=URL.createObjectURL(blob);const a=document.createElement('a');a.href=objectUrl;a.download=doc.original_name;a.click();setTimeout(()=>URL.revokeObjectURL(objectUrl),30000)}catch(e){setMessage(String(e))}finally{setBusy(false)}}
 return <main className="mx-auto max-w-4xl space-y-5 rounded-2xl bg-slate-100 p-6 text-slate-900"><h1 className="text-2xl font-semibold">Documents privés NOVA Brain</h1><p>Les documents sont séparés par entreprise. L'analyse automatique n'est pas encore activée.</p>{message&&<p role="status" className="rounded bg-sky-100 p-3">{message}</p>}{!configured||!session?<p>Connecte-toi d'abord dans <a className="underline" href="/compte-securise">Espace sécurisé</a>.</p>:<><label className="block">Entreprise<select className="w-full rounded border p-3" value={org} onChange={e=>setOrg(e.target.value)}>{orgs.map(o=><option value={o.id} key={o.id}>{o.name}</option>)}</select></label><form onSubmit={upload} className="space-y-3"><label className="block">Document (PDF, Excel, Word, CSV ou TXT, 25 Mo maximum)<input id="nova-document-input" type="file" className="block w-full rounded border bg-white p-3" accept=".pdf,.xlsx,.xls,.docx,.doc,.csv,.txt" onChange={e=>setFile(e.target.files?.[0]||null)}/></label><button disabled={!file||!org||busy} className="rounded bg-sky-700 px-4 py-2 text-white disabled:opacity-50">Importer dans mon espace privé</button></form><h2 className="text-xl font-semibold">Documents enregistrés</h2>{docs.length===0?<p>Aucun document enregistré.</p>:<ul className="space-y-2">{docs.map(d=><li className="flex items-center justify-between rounded bg-white p-3" key={d.id}><span className="break-all">{d.original_name}</span><button type="button" disabled={busy} className="rounded bg-sky-700 px-3 py-2 text-white" onClick={()=>void download(d)}>Télécharger</button></li>)}</ul>}</>}</main>
}
