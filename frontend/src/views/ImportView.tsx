import { useState } from "react";

import {
  importFile,
  scanFolder,
  type ImportResult,
} from "../services/importsService";

/*
 * Import de documents.
 *
 * DEUX CHEMINS, selon l'environnement :
 *
 *   - dans l'application de bureau (Tauri), on ouvre la boite de
 *     dialogue du systeme, qui donne un CHEMIN ;
 *   - dans un navigateur, cette boite n'existe pas : on utilise
 *     le selecteur de fichier HTML, qui donne le CONTENU du
 *     fichier, envoye au backend autrement.
 *
 * Sans ce repli, l'import restait bloque hors Tauri : c'est la
 * cause du bouton qui ne repondait pas dans le navigateur.
 */

function tauriAvailable(): boolean {
  return (
    typeof window !== "undefined" &&
    "__TAURI_INTERNALS__" in window
  );
}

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

  async function browse(directory: boolean) {
    setError("");

    if (!tauriAvailable()) {
      const input = document.createElement("input");

      input.type = "file";

      if (!directory) {
        input.accept =
          ".pdf,.xlsx,.xlsm,.xls,.csv,.docx,.pptx,.txt";
      }

      input.onchange = async () => {
        const file = input.files?.[0];

        if (!file) {
          return;
        }

        setSelectedPath(file.name);

        await sendFile(file);
      };

      input.click();

      return;
    }

    try {
      const dialog = await import(
        "@tauri-apps/plugin-dialog"
      );

      const selected = await dialog.open({
        directory,
        multiple: false,
      });

      if (typeof selected === "string") {
        setSelectedPath(selected);
      }
    } catch (cause) {
      setError(
        cause instanceof Error
          ? cause.message
          : "Selecteur indisponible.",
      );
    }
  }

  async function sendFile(file: File) {
    setLoading(true);

    try {
      const response = await importFile(file);

      setResult(response as ImportResult);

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

  async function handleScan() {
    if (!selectedPath.trim()) {
      setError("Selectionnez un document.");

      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await scanFolder(selectedPath);

      setResult(response);

      onImported?.();
    } catch (cause) {
      setError(
        cause instanceof Error
          ? cause.message
          : "Impossible d'analyser la selection.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="nova-import">
      <p className="nova-lead-text">
        Selectionnez un document metier ou un dossier complet.
        NOVA analyse son contenu et enrichit sa memoire. Aucun
        chemin de dossier n'est a retenir : vous choisissez,
        l'application dispose.
      </p>

      <div className="nova-import-box">
        <span className="nova-import-path">
          {selectedPath || "Aucune selection"}
        </span>

        <div className="nova-import-actions">
          <button
            className="nova-primary"
            onClick={() => browse(false)}
            disabled={loading}
          >
            Choisir un fichier
          </button>

          <button
            className="nova-ghost"
            onClick={() => browse(true)}
            disabled={loading}
          >
            Importer un dossier fournisseur
          </button>

          {tauriAvailable() && (
            <button
              className="nova-ghost"
              onClick={handleScan}
              disabled={loading}
            >
              {loading ? "Analyse..." : "Analyser"}
            </button>
          )}
        </div>

        {!tauriAvailable() && (
          <p className="nova-mode-help">
            Dans le navigateur, l'import se fait fichier par
            fichier. L'import de dossier complet demande
            l'application de bureau.
          </p>
        )}
      </div>

      {error && (
        <div className="nova-empty">{error}</div>
      )}

      {result && (
        <div className="nova-import-result">
          <span>
            {result.documents_count} document(s) integre(s).
          </span>

          <span>
            {result.supplier
              ? `Fournisseur reconnu : ${result.supplier}`
              : "Fournisseur non nomme dans le document."}
          </span>
        </div>
      )}
    </div>
  );
}
