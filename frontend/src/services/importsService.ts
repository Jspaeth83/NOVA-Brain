import type { ImportJob } from "../types/importJob";

export async function getImports(): Promise<ImportJob[]> {

    const response =
        await fetch(
            "/imports.json"
        );

    return response.json();
}