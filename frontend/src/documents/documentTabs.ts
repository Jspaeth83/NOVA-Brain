import { auth } from '../auth/supabase'

export const businessTabs = ['tarifs', 'fournisseurs', 'commandes', 'centre-de-decision'] as const
export type BusinessTab = typeof businessTabs[number]
export type DocumentTab = { organization_id: string; document_id: string; tab: BusinessTab; validated_by: string; validated_at: string }

const url = (import.meta.env.VITE_SUPABASE_URL as string | undefined)?.replace(/\/$/, '')
const key = import.meta.env.VITE_SUPABASE_ANON_KEY as string | undefined

export async function linkedTabs(organizationId: string, documentId?: string): Promise<DocumentTab[]> {
  const query = `select=organization_id,document_id,tab,validated_by,validated_at&organization_id=eq.${encodeURIComponent(organizationId)}${documentId ? `&document_id=eq.${encodeURIComponent(documentId)}` : ''}`
  return auth.table<DocumentTab[]>('nova_document_tabs', query)
}

async function mutate(method: 'POST' | 'DELETE', query: string, body?: unknown) {
  await auth.refresh()
  if (!auth.session || !url || !key) throw new Error('Session Supabase requise')
  const response = await fetch(`${url}/rest/v1/nova_document_tabs${query}`, {
    method,
    headers: { apikey: key, Authorization: `Bearer ${auth.session.access_token}`, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
    body: body ? JSON.stringify(body) : undefined,
  })
  if (!response.ok) throw new Error(`Classement refusé (${response.status}) : ${(await response.text()).slice(0, 300)}`)
}

export async function validateDocumentTabs(organizationId: string, documentId: string, selected: BusinessTab[]) {
  if (!auth.session) throw new Error('Connexion requise')
  const existing = await linkedTabs(organizationId, documentId)
  const selectedSet = new Set(selected)
  const toAdd = selected.filter(tab => !existing.some(row => row.tab === tab))
  const toRemove = existing.filter(row => !selectedSet.has(row.tab))
  if (toAdd.length) await mutate('POST', '', toAdd.map(tab => ({ organization_id: organizationId, document_id: documentId, tab, validated_by: auth.session!.user.id })))
  for (const row of toRemove) await mutate('DELETE', `?organization_id=eq.${encodeURIComponent(organizationId)}&document_id=eq.${encodeURIComponent(documentId)}&tab=eq.${encodeURIComponent(row.tab)}`)
  return linkedTabs(organizationId, documentId)
}
