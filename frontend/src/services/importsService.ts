import { apiPost } from "./apiClient";

export interface ImportDocument {
  name: string;
  path: string;
  extension: string;
  size: number;
}

export interface ImportMemory {
  clients: number;
  suppliers: number;
  products: number;
  contracts: number;
  orders: number;
  invoices: number;
  opportunities: number;
  revenue: number;
  commission: number;
}

export interface ImportResult {
  success: boolean;
  supplier: string;
  folder: string;
  documents_count: number;
  documents: ImportDocument[];
  memory?: ImportMemory;
}

export async function scanFolder(
  folderPath: string,
): Promise<ImportResult> {
  return apiPost<ImportResult>("/import/scan", {
    folder_path: folderPath,
  });
}
