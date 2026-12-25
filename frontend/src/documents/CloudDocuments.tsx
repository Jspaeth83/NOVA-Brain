import { useEffect, useState, type FormEvent } from 'react'
import { auth, configured } from '../auth/supabase'
import DocumentClassification from './DocumentClassification'

type Org = { id: string; name: string }
type Document = { id: string; organization_id: string; original_name: string; object_path: string; created_at: string }
type Candidate = { page: number; product: string; price: number; volume?: string; colour?: string; house?: string; supplier?: string; status: string }
type Evidence = { document_id: string; page_count: number; requires_ocr: boolean; review_required: boolean; routing?: { kind?: string; suggested_tabs?: string[]; review_required?: boolean; status?: string }; extracted_products?: Candidate[]; pages: { page: number; text: string; truncated: boolean; status: string }[] }
const base = (import.meta.env.VITE_SUPABASE_URL as string | undefined)?.replace(/\/$/, '')
const api = (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/$/, '')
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
 const [orgs,setOrgs]=useState<Org[]>([]);const [org,setOrg]=useState('');const [docs,setDocs]=useState<Document[]>([]);const [file,setFile]=useState<File|null>(null);const [message,setMessage]=useState('');const [busy,setBusy]=useState(false);const [evidence,setEvidence]=useState<Evidence|null>(null)
 const session=auth.session
 async function loadDocs(id:string){if(!id)return;setDocs(await auth.table<Document[]>('nova_documents',`select=id,organization_id,original_name,object_path,created_at&organization_id=eq.${encodeURIComponent(id)}&order=created_at.desc&limit=100`))}
 useEffect(()=>{let active=true;(async()=>{if(!auth.session)return;await auth.refresh();if(!active)return;const list=await auth.table<Org[]>('nova_organizations','select=id,name&order=name.asc');if(active){setOrgs(list);setOrg(list[0]?.id||'')}})().catch(e=>setMessage(String(e)));return()=>{active=false}},[])
 useEffect(()=>{setEvidence(null);loadDocs(org).catch(e=>setMessage(String(e)))},[org])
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
 async function analyze(doc:Document){setBusy(true);setMessage('');setEvidence(null);try{
  if(!api)throw new Error('Adresse du moteur d’analyse non configurée')
  await auth.refresh();if(!auth.session)throw new Error('Session expirée')
  const response=await fetch(`${api}/api/cloud/documents/${encodeURIComponent(doc.id)}/pdf-evidence`,{headers:{Authorization:`Bearer ${auth.session.access_token}`}})
  if(!response.ok){const text=await response.text();throw new Error(`Analyse ${response.status} : ${text.slice(0,300)}`)}
  const result=await response.json() as Evidence
  if(!Array.isArray(result.pages))throw new Error('Réponse du moteur invalide')
  setEvidence(result)
 }catch(error){setMessage(error instanceof Error?error.message:String(error))}finally{setBusy(false)}}
 const candidates=evidence?.extracted_products||[]
 return <main className="mx-auto max-w-4xl space-y-5 rounded-2xl bg-slate-100 p-6 text-slate-900"><h1 className="text-2xl font-semibold">Documents privés NOVA Brain</h1><p>Import privé et propositions du lecteur de tarifs d’Import. Aucune donnée commerciale n’est enregistrée sans validation.</p>{message&&<p role="status" className="rounded bg-sky-100 p-3">{message}</p>}{!configured||!session?<p>Connecte-toi d'abord dans <a className="underline" href="/compte-securise">Espace sécurisé</a>.</p>:<><label className="block">Entreprise<select className="w-full rounded border p-3" value={org} onChange={e=>setOrg(e.target.value)}>{orgs.map(o=><option value={o.id} key={o.id}>{o.name}</option>)}</select></label><form onSubmit={upload} className="space-y-3"><label className="block">Document (PDF, Excel, Word, CSV ou TXT, 25 Mo maximum)<input id="nova-document-input" type="file" className="block w-full rounded border bg-white p-3" accept=".pdf,.xlsx,.xls,.docx,.doc,.csv,.txt" onChange={e=>setFile(e.target.files?.[0]||null)}/></label><button disabled={!file||!org||busy} className="rounded bg-sky-700 px-4 py-2 text-white disabled:opacity-50">Importer dans mon espace privé</button></form><h2 className="text-xl font-semibold">Documents enregistrés</h2>{docs.length===0?<p>Aucun document enregistré.</p>:<ul className="space-y-2">{docs.map(d=><li className="flex flex-wrap items-center justify-between gap-3 rounded bg-white p-3" key={d.id}><span className="break-all">{d.original_name}</span><div className="flex gap-2"><button type="button" disabled={busy} className="rounded bg-sky-700 px-3 py-2 text-white disabled:opacity-50" onClick={()=>void download(d)}>Télécharger</button>{d.original_name.toLowerCase().endsWith('.pdf')&&<button type="button" disabled={busy} className="rounded bg-indigo-700 px-3 py-2 text-white disabled:opacity-50" onClick={()=>void analyze(d)}>{busy?'Patiente…':'Analyser'}</button>}</div></li>)}</ul>}{evidence&&<section className="space-y-4 rounded-xl border border-slate-300 bg-white p-4" aria-label="Résultat de l’analyse PDF"><h2 className="text-xl font-semibold">Synthèse commerciale : {candidates.length} proposition(s) à vérifier</h2><p className="text-sm">Source : {evidence.page_count} page(s). Aucun prix ou produit n’a été ajouté au catalogue.</p><DocumentClassification key={`${org}-${evidence.document_id}`} organizationId={org} documentId={evidence.document_id} routing={evidence.routing}/>{candidates.length===0?<p className="rounded bg-amber-50 p-3">Aucune ligne de tarif reconnue avec certitude par le lecteur existant. Consulte la source, sans supposer de prix.</p>:<ul className="space-y-2">{candidates.map((c,i)=><li key={`${c.page}-${i}`} className="rounded border border-slate-200 p-3"><strong>{c.product}</strong><p>Prix relevé : {c.price} € {c.volume||''} {c.colour||''}</p><p className="text-sm text-slate-600">Page {c.page} · À vérifier {c.house?`· ${c.house}`:''}</p></li>)}</ul>}{evidence.requires_ocr&&<p className="rounded bg-amber-50 p-3">Certaines pages nécessitent une reconnaissance OCR.</p>}<details className="rounded border p-3"><summary className="cursor-pointer font-semibold">Voir le texte source, page par page</summary><div className="mt-3 space-y-2">{evidence.pages.map(p=><details key={p.page} className="rounded border p-3"><summary className="cursor-pointer font-semibold">Page {p.page}{p.truncated?' (texte tronqué)':''}</summary><pre className="mt-3 whitespace-pre-wrap break-words text-sm">{p.text||'Aucun texte extractible sur cette page.'}</pre></details>)}</div></details></section>}</>}</main>
}
