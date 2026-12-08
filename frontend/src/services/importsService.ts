import { API_URL, apiPost } from "./apiClient";

export interface ImportDocument {
  name: string;
  relative?: string;
  path?: string;
  extension?: string;
  size: number;
}

export interface ImportResult {
  success: boolean;
  supplier: string;
  folder: string;
  documents_count: number;
  skipped_count?: number;
  documents: ImportDocument[];
  message?: string;
}

/*
 * Import par chemin. Disponible dans l'application de bureau, ou
 * le systeme fournit un chemin reel.
 */

export async function scanFolder(
  folderPath: string,
): Promise<ImportResult> {
  return apiPost<ImportResult>("/import/scan", {
    folder_path: folderPath,
  });
}

/*
 * Import d'un fichier choisi dans le navigateur : un seul
 * document, envoye au backend qui le range lui-meme.
 *
 * LE NOM DU CHAMP ETAIT FAUX, ET C'EST LA CORRECTION :
 *
 * cette fonction envoyait "file", au singulier. La route
 * backend /workspace/upload attend "files", au pluriel :
 *
 *     async def post_upload(
 *         files: list[UploadFile] = File(...),
 *         subfolder: str = Form("imports"),
 *     )
 *
 * FastAPI ne trouvait donc aucun fichier dans la requete et
 * repondait 422 Unprocessable Content. Le bouton "Importer un
 * fichier" ne pouvait pas fonctionner.
 *
 * Le champ porte desormais le meme nom que celui du dossier, et
 * que celui qu'attend le serveur.
 */

export async function importFile(
  file: File,
): Promise<ImportResult> {
  const body = new FormData();

  body.append("files", file, file.name);

  body.append("subfolder", "imports");

  return send(body);
}

/*
 * Import d'un DOSSIER COMPLET depuis le navigateur.
 *
 * Le navigateur ne donne pas de chemin, mais il donne, pour
 * chaque fichier, son chemin relatif dans le dossier choisi — a
 * condition d'utiliser webkitdirectory. C'est ce qui permet de
 * reconstituer l'arborescence cote backend.
 *
 * Le nom du dossier choisi devient le nom du fournisseur. Les
 * sous-dossiers (Tarifs, Factures, Clients...) sont conserves :
 * NOVA s'en sert pour reconnaitre la nature de chaque document.
 */

export async function importFolder(
  files: File[],
  folderName: string,
): Promise<ImportResult> {
  const body = new FormData();

  files.forEach((file) => {
    const relative =
      (file as File & { webkitRelativePath?: string })
        .webkitRelativePath || file.name;

    body.append("files", file, relative);
  });

  body.append("subfolder", folderName);

  return send(body);
}

async function send(body: FormData) {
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
