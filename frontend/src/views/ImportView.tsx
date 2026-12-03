import { useState } from "react";

import {
  scanFolder,
  type ImportResult,
} from "../services/importsService";

import { open } from "@tauri-apps/plugin-dialog";

export default function ImportView({
  onImported,
}: {
  onImported?: () => void;
}) {

  const [selectedPath, setSelectedPath] =
    useState("");

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  const [result, setResult] =
    useState<ImportResult | null>(null);

  async function browse(
    directory: boolean,
  ) {

    try {

      const selected = await open({
        directory,
        multiple: false,
        filters: directory
          ? undefined
          : [
              {
                name: "Documents",
                extensions: [
                  "pdf",
                  "xlsx",
                  "xls",
                  "xlsm",
                  "docx",
                  "csv",
                  "txt",
                ],
              },
            ],
      });

      if (typeof selected === "string") {
        setSelectedPath(selected);
      }

    } catch (cause) {

      console.error(cause);

    }

  }

  async function handleScan() {

    if (!selectedPath.trim()) {

      setError(
        "Veuillez selectionner un fichier ou un dossier.",
      );

      return;

    }

    try {

      setLoading(true);
      setError("");

      const response = await scanFolder(
        selectedPath,
      );

      setResult(response);

      if (onImported) {
        onImported();
      }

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

    <div className="max-w-7xl mx-auto space-y-8">

      <div className="bg-gradient-to-br from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-12 shadow-2xl">

        <h1 className="text-5xl font-black mb-6">
          Import
        </h1>

        <p className="text-xl text-zinc-300 max-w-4xl">
          Selectionnez un document metier ou un
          dossier complet. NOVA analysera
          automatiquement son contenu et enrichira
          sa memoire.
        </p>

      </div>

      <div className="bg-white rounded-3xl p-8 shadow-lg">

        <label className="block font-semibold mb-3">
          Fichier ou dossier a analyser
        </label>

        <input
          type="text"
          value={selectedPath}
          readOnly
          placeholder="Aucune selection"
          className="w-full border border-zinc-300 rounded-2xl px-5 py-4 bg-zinc-50 mb-6"
        />

        <div className="flex flex-wrap gap-4 mb-8">

          <button
            onClick={() => browse(false)}
            className="px-6 py-4 rounded-2xl bg-blue-600 text-white hover:bg-blue-700 transition"
          >
            Importer un fichier
          </button>

          <button
            onClick={() => browse(true)}
            className="px-6 py-4 rounded-2xl bg-zinc-900 text-white hover:bg-zinc-800 transition"
          >
            Importer un dossier
          </button>

          <button
            onClick={handleScan}
            disabled={loading}
            className="px-6 py-4 rounded-2xl bg-green-600 text-white hover:bg-green-700 transition disabled:opacity-50"
          >
            {loading
              ? "Analyse en cours..."
              : "Analyser"}
          </button>

        </div>

        {error && (
          <div className="p-5 rounded-2xl bg-red-50 border border-red-200 text-red-600">
            {error}
          </div>
        )}

      </div>

      {result && (

        <div className="bg-green-50 border border-green-200 rounded-3xl p-8">

          <h2 className="text-2xl font-bold mb-6">
            Analyse terminee
          </h2>

          <div className="grid md:grid-cols-3 gap-6">

            <Info
              label="Fournisseur"
              value={result.supplier}
            />

            <Info
              label="Documents detectes"
              value={String(
                result.documents_count,
              )}
            />

            <Info
              label="Dossier"
              value={result.folder}
            />

          </div>

          {result.memory && (

            <div className="grid md:grid-cols-4 gap-6 mt-8">

              <Info
                label="Clients"
                value={String(
                  result.memory.clients,
                )}
              />

              <Info
                label="Fournisseurs"
                value={String(
                  result.memory.suppliers,
                )}
              />

              <Info
                label="CA"
                value={`${result.memory.revenue} EUR`}
              />

              <Info
                label="Commissions"
                value={
                  `${result.memory.commission} EUR`
                }
              />

            </div>

          )}

        </div>

      )}

    </div>

  );

}

function Info({
  label,
  value,
}: {
  label: string;
  value: string;
}) {

  return (

    <div>

      <div className="text-sm text-zinc-500">
        {label}
      </div>

      <div className="font-semibold break-all">
        {value}
      </div>

    </div>

  );

}
