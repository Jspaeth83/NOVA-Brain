const API_URL =
    "http://127.0.0.1:8000";

export interface ImportResult {

    success: boolean;

    supplier: string;

    folder: string;

    documents_count: number;

    documents: {
        name: string;
        path: string;
        extension: string;
        size: number;
    }[];

}

export async function scanFolder(
    folderPath: string,
): Promise<ImportResult> {

    const response = await fetch(
        `${API_URL}/import/scan`,
        {
            method: "POST",
            headers: {
                "Content-Type":
                    "application/json",
            },
            body: JSON.stringify({
                folder_path: folderPath,
            }),
        },
    );

    if (!response.ok) {

        throw new Error(
            "Erreur import NOVA",
        );

    }

    return response.json();

}