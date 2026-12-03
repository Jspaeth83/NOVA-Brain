import type { BrainAnalysis } from "../types/brain";
import { apiGet } from "./apiClient";

export async function getBrainAnalysis(): Promise<BrainAnalysis> {
  return apiGet<BrainAnalysis>("/brain/analyze");
}

export async function getMemorySummary(): Promise<Record<string, unknown>> {
  return apiGet<Record<string, unknown>>("/memory");
}
