import { apiGet, apiPost } from "./apiClient";

import type { SupplierRecord } from "../types/supplierRecord";

export interface SupplierFolderOption {
  name: string;
  path: string;
}

export async function getSuppliers(): Promise<
  SupplierRecord[]
> {
  return apiGet<SupplierRecord[]>("/suppliers");
}

export async function getSupplierFolders() {
  return apiGet<{ folders: SupplierFolderOption[] }>("/suppliers/folders");
}

export async function linkSupplierFolder(supplier: string, path: string) {
  return apiPost<{ supplier: string; paths: string[] }>(
    "/suppliers/links",
    { supplier, path },
  );
}
