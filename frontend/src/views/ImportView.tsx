import { useState } from "react";

import {
  scanFolder,
  type ImportResult,
} from "../services/importsService";

import { open } from "@tauri-apps/plugin-dialog";

export default function ImportView() {
  const [selectedPath, setSelectedPath] =
    useState("");

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  const [result, setResult] =
    useState<ImportResult | null>(
      null,
    );

  async function handleBrowseFolder() {
    try {
      const selected = await open({
        directory: true,
        multiple: false,
      });

      if (
        typeof selected === "string"
      ) {
        setSelectedPath(selected);
      }
    } catch (error) {
      console.error(error);
    }
  }

  async function handleBrowseFile() {
    try {
      const selected = await open({
        directory: false,
        multiple: false,
        filters: [
          {
            name: "Documents",
            extensions: [
              "pdf",
              "xlsx",
              "xls",
              "doc",
              "docx",
              "csv",
              "txt",
              "eml",
              "msg",
              "ppt",
              "pptx",
            ],
          },
        ],
      });

      if (
        typeof selected === "string"
      ) {
        setSelectedPath(selected);
      }
    } catch (error) {
      console.error(error);
    }
  }

  async function handleScan() {
    if (
      !selectedPath.trim()
    ) {
      setError(
        "Veuillez sélectionner un fichier ou un dossier.",
      );
      return;
    }

    try {
      setLoading(true);
      setError("");

      const response =
        await scanFolder(
          selectedPath,
        );

      setResult(response);
    } catch {
      setError(
        "Impossible d'analyser la sélection.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="max-w-7xl mx-auto space-y-8">
      <div className="bg-gradient-to-br from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-12 shadow-2xl">
        <h1 className="text-5xl font-black mb-6">
          Import
        </h1>

        <p className="text-xl text-zinc-300 max-w-4xl">
          Sélectionnez un document
          métier ou un dossier complet.
          NOVA analysera
          automatiquement son contenu
          et enrichira sa mémoire.
        </p>
      </div>

      <div className="bg-white rounded-3xl p-8 shadow-lg">
        <label className="block font-semibold mb-3">
          Fichier ou dossier à
          analyser
        </label>

        <div className="flex gap-4 mb-6">
          <input
            type="text"
            value={selectedPath}
            readOnly
            className="flex-1 border border-zinc-300 rounded-2xl px-5 py-4 bg-zinc-50"
          />
        </div>

        <div className="flex flex-wrap gap-4 mb-8">
          <button
            onClick={
              handleBrowseFile
            }
            className="px-6 py-4 rounded-2xl bg-blue-600 text-white hover:bg-blue-700 transition"
          >
            Importer un fichier
          </button>

          <button
            onClick={
              handleBrowseFolder
            }
            className="px-6 py-4 rounded-2xl bg-zinc-900 text-white hover:bg-zinc-800 transition"
          >
            Importer un dossier
          </button>
        </div>

        <div className="border-2 border-dashed border-zinc-300 rounded-3xl p-16 text-center">
          <h2 className="text-3xl font-bold mb-4">
            Analyse documentaire
          </h2>

          <p className="text-zinc-500 max-w-2xl mx-auto mb-8">
            PDF, Excel, Word,
            catalogues, tarifs,
            contrats, commandes,
            factures et documents
            fournisseurs.
          </p>

          <button
            onClick={handleScan}
            disabled={loading}
            className="bg-blue-600 hover:bg-blue-700 text-white font-semibold px-8 py-4 rounded-2xl transition disabled:opacity-50"
          >
            {loading
              ? "Analyse en cours..."
              : "Analyser"}
          </button>
        </div>

        {error && (
          <div className="mt-6 p-5 rounded-2xl bg-red-50 border border-red-200 text-red-600">
            {error}
          </div>
        )}
      </div>

      {result && (
        <div className="space-y-6">
          <div className="bg-green-50 border border-green-200 rounded-3xl p-8">
            <h2 className="text-2xl font-bold mb-4">
              Analyse terminée
            </h2>

            <div className="grid md:grid-cols-2 gap-4">
              <div>
                <div className="text-sm text-zinc-500">
                  Fournisseur
                </div>

                <div className="font-semibold">
                  {result.supplier}
                </div>
              </div>

              <div>
                <div className="text-sm text-zinc-500">
                  Documents détectés
                </div>

                <div className="font-semibold">
                  {
                    result.documents_count
                  }
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}