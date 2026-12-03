export interface DiagnosticDocument {
  name: string;
  path: string;
  extension: string;
  size: number;
}

export interface Diagnostic {
  vault_path: string;
  vault_exists: boolean;
  documents?: number;
  documents_supportes?: DiagnosticDocument[];
  fichiers_de_ventes?: DiagnosticDocument[];
  message: string;
}

export interface DocumentOrigin {
  document: string;
  supplier: string;
  house: string;
  source: string;
}

export interface DocumentRead {
  document: string;
  sheet: string;
  kind: string;
  roles: string[];
  rows: number;
  merged?: number;
}

export interface UnreadableDocument {
  name: string;
  extension: string;
  text_characters: number;
  embedded_images: number;
  image_bytes: number;
  readable: boolean;
  reason: string;
  advice: string;
}

export interface MergeRow {
  alias: string;
  canonical: string;
}

export interface PendingMerge {
  alias: string;
  canonical: string;
  ratio: number;
  blocked_by?: string;
}

export interface SheetSkipped {
  name: string;
  reason: string;
  rows: number;
}

export interface RefreshResult {
  success: boolean;
  clients: number;
  suppliers: number;
  products: number;
  sales: number;
  revenue: number;
  commission: number;
  aliases_declared: number;
  reference_sheet?: string;
  sheets_skipped?: SheetSkipped[];
  documents_read?: DocumentRead[];
  origins?: DocumentOrigin[];
  unreadable?: UnreadableDocument[];
  merged?: MergeRow[];
  pending_merges?: PendingMerge[];
  excel_errors: string[];
  referential_errors: string[];
}
