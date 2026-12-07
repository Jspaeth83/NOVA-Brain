import { apiPost, API_URL } from "./apiClient";

export interface ImportDocument {
  name: string;
  path: string;
  extension: string;
  size: number;
}

export interface ImportMemory {
  clients: number;
  suppliers: number;
  products: number;
  contracts: number;
  orders: number;
  invoices: number;
  opportunities: number;
  revenue: number;
  commission: number;
}

export interface ImportResult {
  success: boolean;
  supplier: string;
  folder: string;
  documents_count: number;
  documents: ImportDocument[];
  memory?: ImportMemory;
  message?: string;
}

/*
 * Import d'un dossier, par son chemin. Disponible dans
 * l'application de bureau, ou le systeme fournit un chemin.
 */

export async function scanFolder(
  folderPath: string,
): Promise<ImportResult> {
  return apiPost<ImportResult>("/import/scan", {
    folder_path: folderPath,
  });
}

/*
 * Import d'un fichier choisi dans le navigateur.
 *
 * Le navigateur ne donne pas de chemin : il donne le contenu.
 * Le fichier est donc envoye au backend en multipart, qui le
 * range lui-meme dans son espace de travail.
 */

export async function importFile(
  file: File,
): Promise<ImportResult> {
  const body = new FormData();

  body.append("file", file, file.name);

  const response = await fetch(
    `${API_URL}/workspace/upload`,
    {
      method: "POST",
      body,
    },
  );

  if (!response.ok) {
    throw new Error(
      `NOVA API /workspace/upload (${response.status})`,
    );
  }

  return (await response.json()) as ImportResult;
}
