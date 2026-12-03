import type { KnowledgeSummary } from "../types/knowledge";
import { apiGet } from "./apiClient";

export async function getKnowledgeSummary(): Promise<
  KnowledgeSummary
> {
  return apiGet<KnowledgeSummary>("/knowledge");
}
