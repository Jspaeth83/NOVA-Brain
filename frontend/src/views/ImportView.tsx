import { useState } from "react";

import {
  importFile,
  importFolder,
  scanFolder,
  type ImportResult,
} from "../services/importsService";

/*
 * Import de documents.
 *
 * TROIS CHEMINS, selon ce que l'utilisateur possede et
 * l'environnement dans lequel il travaille :
 *
 *   1. dans l'application de bureau (Tauri), la boite de dialogue
 *      du systeme donne un CHEMIN : le backend lit le dossier
 *      directement ;
 *   2. dans un navigateur, un fichier seul est envoye par son
 *      CONTENU ;
 *   3. dans un navigateur, un DOSSIER COMPLET est envoye par son
 *      contenu, sous-dossiers compris, grace a l'attribut
 *      webkitdirectory. L'arborescence est reconstituee cote
 *      backend : NOVA en deduit le fournisseur et la nature de
 *      chaque document.
 */

function tauriAvailable(): boolean {
  return (
    typeof window !== "undefined" &&
    "__TAURI_INTERNALS__" in window
  );
}

const ACCEPTED =
  ".pdf,.xlsx,.xlsm,.xls,.csv,.docx,.pptx,.txt";

export default function ImportView({
  onImported,
}: {
  onImported?: () => void;
}) {
  const [selectedPath, setSelectedPath] = useState("");

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState("");

  const [result, setResult] =
    useState<ImportResult | null>(null);

  async function send(
    task: () => Promise<ImportResult>,
    label: string,
  ) {
    setLoading(true);
    setError("");

    try {
      const response = await task();

      setResult(response);
      setSelectedPath(label);
      onImported?.();
    } catch (cause) {
      setError(
        cause instanceof Error
          ? cause.message
          : "Import impossible.",
      );
    } finally {
      setLoading(false);
    }
  }

  function pickFile() {
    const input = document.createElement("input");

    input.type = "file";
    input.accept = ACCEPTED;

    input.onchange = async () => {
      const file = input.files?.[0];

      if (!file) {
        return;
      }

      await send(
        () => importFile(file),
        file.name,
      );
    };

    input.click();
  }

  function pickFolder() {
    if (tauriAvailable()) {
      pickFolderTauri();

      return;
    }

    const input = document.createElement("input");

    input.type = "file";

    input.setAttribute("webkitdirectory", "");

    input.setAttribute("directory", "");

    input.multiple = true;

    input.onchange = async () => {
      const list = input.files;

      if (!list || list.length === 0) {
        return;
      }

      const files = Array.from(list);

      const first =
        (files[0] as File & {
          webkitRelativePath?: string;
        }).webkitRelativePath || "";

      const root = first.split("/")[0] || "import";

      await send(
        () => importFolder(files, root),
        `${root} (${files.length} fichiers)`,
      );
    };

    input.click();
  }

  async function pickFolderTauri() {
    try {
      const dialog = await import(
        "@tauri-apps/plugin-dialog"
      );

      const selected = await dialog.open({
        directory: true,
        multiple: false,
      });

      if (typeof selected !== "string") {
        return;
      }

      await send(
        () => scanFolder(selected),
        selected,
      );
    } catch (cause) {
      setError(
        cause instanceof Error
          ? cause.message
          : "Selecteur indisponible.",
      );
    }
  }

  return (
    <div className="nova-import">
      <p className="nova-lead-text">
        Deposez un document ou un dossier fournisseur complet.
        NOVA analyse son contenu et enrichit sa memoire. Aucun
        chemin n'est a retenir : vous choisissez, l'application
        dispose.
      </p>

      <div className="nova-import-box">
        <span className="nova-import-path">
          {selectedPath || "Aucune selection"}
        </span>

        <div className="nova-import-actions">
          <button
            className="nova-primary"
            onClick={pickFolder}
            disabled={loading}
          >
            {loading
              ? "Analyse en cours..."
              : "Importer un dossier fournisseur"}
          </button>

          <button
            className="nova-ghost"
            onClick={pickFile}
            disabled={loading}
          >
            Importer un fichier
          </button>
        </div>

        <p className="nova-mode-help">
          Un dossier fournisseur peut contenir des sous-dossiers
          (Tarifs, Factures, Clients, Commissions). NOVA les
          conserve : c'est ainsi qu'il reconnait la nature de
          chaque document.
        </p>
      </div>

      {error && (
        <div className="nova-empty">{error}</div>
      )}

      {result && (
        <div className="nova-import-result">
          <span>
            {result.documents_count} document(s) integre(s)
            {result.skipped_count
              ? `, ${result.skipped_count} ignore(s)`
              : ""}
            .
          </span>

          {result.supplier && (
            <span>
              Fournisseur : {result.supplier}
            </span>
          )}

          {result.documents?.length ? (
            <span>
              {result.documents
                .slice(0, 8)
                .map(
                  (item) =>
                    item.relative || item.name,
                )
                .join(" · ")}
              {result.documents.length > 8
                ? ` · +${result.documents.length - 8} autres`
                : ""}
            </span>
          ) : null}
        </div>
      )}
    </div>
  );
}
