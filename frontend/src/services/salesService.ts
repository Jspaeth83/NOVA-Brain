import type { SalesData } from "../types/sales";
import { apiGet } from "./apiClient";

export async function getSales(): Promise<SalesData> {
  return apiGet<SalesData>("/sales");
}
