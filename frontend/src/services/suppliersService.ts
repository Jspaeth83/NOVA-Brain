import type { SupplierRecord } from "../types/supplierRecord";
import { apiGet } from "./apiClient";

export async function getSuppliers(): Promise<
  SupplierRecord[]
> {
  return apiGet<SupplierRecord[]>("/suppliers");
}