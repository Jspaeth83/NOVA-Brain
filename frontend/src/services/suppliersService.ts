import { apiGet } from "./apiClient";

import type { SupplierRecord } from "../types/supplierRecord";

export async function getSuppliers(): Promise<
  SupplierRecord[]
> {
  return apiGet<SupplierRecord[]>("/suppliers");
}
