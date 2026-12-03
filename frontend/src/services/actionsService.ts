import type { ActionPlan } from "../types/actions";

import type {
  Diagnostic,
  RefreshResult,
} from "../types/diagnostics";

import { apiGet, apiPost } from "./apiClient";

export async function getActionPlan(): Promise<ActionPlan> {
  return apiGet<ActionPlan>("/actions");
}

export async function refreshAnalysis(): Promise<RefreshResult> {
  return apiPost<RefreshResult>("/refresh", {});
}

export async function getDiagnostic(): Promise<Diagnostic> {
  return apiGet<Diagnostic>("/diagnostic");
}
