import type { KnowledgeSummary } from "../types/knowledge";

export async function getKnowledgeSummary():
Promise<KnowledgeSummary> {

    const response =
        await fetch(
            "/knowledge.json"
        );

    return response.json();
}