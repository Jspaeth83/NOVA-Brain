import { API_URL, apiPost } from "./apiClient";
import { trackLoading } from "./loadingTracker";
export interface ImportDocument { name: string; relative?: string; path?: string; extension?: string; size: number; }
export interface ImportResult { success: boolean; supplier: string; folder: string; documents_count: number; skipped_count?: number; documents: ImportDocument[]; message?: string; routing_saved?: boolean; }
export type DocumentKind = "ventes" | "tarif" | "devis" | "commande" | "livraison" | "proforma" | "facture" | "inconnu";
export const DOCUMENT_KINDS: DocumentKind[] = ["inconnu", "ventes", "tarif", "devis", "commande", "livraison", "proforma", "facture"];
export interface ReviewedDocument { name: string; kind: DocumentKind; suggested_tab: string; classification_basis: string; requires_review: boolean; selected: boolean; imported: boolean; extraction_status?: string; }
export interface FolderReview { folder: string; documents: ReviewedDocument[]; count: number; message: string; }
export function reviewFolder(folderPath: string): Promise<FolderReview> { return apiPost<FolderReview>("/import/review", { folder_path: folderPath }); }
export function confirmFolderSelection(folderPath: string, selected: string[], decisions: Record<string, DocumentKind>): Promise<ImportResult> {
  return apiPost<ImportResult>("/import/confirm-selection", { folder_path: folderPath, selected, decisions });
}
export function scanFolder(folderPath: string): Promise<ImportResult> { return apiPost<ImportResult>("/import/scan", { folder_path: folderPath }); }
export function importFile(file: File): Promise<ImportResult> { const body = new FormData(); body.append("files", file, file.name); body.append("subfolder", "imports"); return send(body); }
export function importFolder(files: File[], folderName: string): Promise<ImportResult> {
  const body = new FormData();
  files.forEach(file => body.append("files", file, (file as File & { webkitRelativePath?: string }).webkitRelativePath || file.name));
  body.append("subfolder", folderName);
  return send(body);
}
function send(body: FormData): Promise<ImportResult> { return trackLoading((async () => {
  const response = await fetch(`${API_URL}/workspace/upload`, { method: "POST", body });
  if (!response.ok) throw new Error(`NOVA API /workspace/upload (${response.status})`);
  return (await response.json()) as ImportResult;
})(), "Import en cours"); }
