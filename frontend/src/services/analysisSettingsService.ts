import { apiGet, apiPost } from "./apiClient";

export interface AnalysisThresholds {
  supplier_dependency_warning_pct: number | null;
  supplier_dependency_critical_pct: number | null;
  client_concentration_warning_pct: number | null;
  client_concentration_critical_pct: number | null;
  inactive_months_warning: number | null;
  inactive_months_critical: number | null;
}

export function getAnalysisThresholds(): Promise<AnalysisThresholds> {
  return apiGet<AnalysisThresholds>("/settings/analysis");
}

export function saveAnalysisThresholds(
  thresholds: AnalysisThresholds,
): Promise<AnalysisThresholds> {
  return apiPost<AnalysisThresholds>("/settings/analysis", thresholds);
}
