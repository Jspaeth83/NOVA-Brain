import type { KnowledgeSummary } from "../types/knowledge";

export async function getKnowledgeSummary(): Promise<KnowledgeSummary> {

  const response = await fetch(
    "http://127.0.0.1:8000/knowledge"
  );

  return response.json();

}