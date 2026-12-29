import { apiGet } from "./apiClient";
import type { BudgetDashboard } from "../types/budget";

export function getBudgetDashboard(): Promise<BudgetDashboard> {
  return apiGet<BudgetDashboard>("/budget");
}
