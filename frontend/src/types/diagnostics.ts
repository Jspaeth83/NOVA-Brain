export interface RefreshResult {
  success: boolean;
  clients: number;
  suppliers: number;
  sales: number;
  revenue: number;
  commission: number;
  aliases_declared: number;
  merged: { alias: string; canonical: string }[];
  pending_merges: {
    alias: string;
    canonical: string;
    ratio: number;
  }[];
  excel_errors: string[];
  referential_errors: string[];
}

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
