import { useState } from "react";

import {
  scanFolder,
  type ImportResult,
} from "../services/importsService";

export default function ImportView() {

  const [folderPath, setFolderPath] =
    useState("");

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  const [result, setResult] =
    useState<ImportResult | null>(
      null
    );

  async function handleScan() {

    if (!folderPath.trim()) {

      setError(
        "Veuillez saisir un chemin de dossier."
      );

      return;
    }

    try {

      setLoading(true);
      setError("");

      const response =
        await scanFolder(
          folderPath
        );

      setResult(
        response
      );

    } catch {

      setError(
        "Impossible d'analyser le dossier."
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
          Importez un dossier métier.
          NOVA analysera automatiquement
          les documents et construira sa
          mémoire commerciale.
        </p>

      </div>

      <div className="bg-white rounded-3xl p-8 shadow-lg">

        <div className="mb-8">

          <label className="block font-semibold mb-3">

            Chemin du dossier

          </label>

          <input
            type="text"
            value={folderPath}
            onChange={(e) =>
              setFolderPath(
                e.target.value
              )
            }
            placeholder="D:\NOVA\Suppliers\Nom du fournisseur"
            className="w-full border border-zinc-300 rounded-2xl px-5 py-4 focus:outline-none focus:ring-2 focus:ring-blue-500"
          />

        </div>

        <div className="border-2 border-dashed border-zinc-300 rounded-3xl p-16 text-center">

          <div className="text-6xl mb-6">
            📂
          </div>

          <h2 className="text-3xl font-bold mb-4">
            Analyse documentaire
          </h2>

          <p className="text-zinc-500 max-w-2xl mx-auto mb-8">
            Catalogues, tarifs,
            contrats, PDF,
            Excel, Word,
            documentations fournisseurs
            et documents métier.
          </p>

          <button

            onClick={
              handleScan
            }

            disabled={
              loading
            }

            className="bg-blue-600 hover:bg-blue-700 text-white font-semibold px-8 py-4 rounded-2xl transition disabled:opacity-50"

          >

            {loading
              ? "Analyse en cours..."
              : "Analyser le dossier"}

          </button>

        </div>

        {error && (

          <div className="mt-6 bg-red-50 border border-red-200 text-red-600 rounded-2xl p-5">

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
                  {result.documents_count}
                </div>

              </div>

            </div>

          </div>

          <div className="bg-white rounded-3xl p-8 shadow-lg">

            <h2 className="text-2xl font-bold mb-6">
              Documents détectés
            </h2>

            <div className="space-y-3">

              {result.documents.map(
                (
                  document,
                  index
                ) => (

                  <div
                    key={index}
                    className="border border-zinc-200 rounded-2xl p-4"
                  >

                    <div className="font-semibold">
                      {document.name}
                    </div>

                    <div className="text-sm text-zinc-500">
                      {document.extension}
                    </div>

                  </div>

                )
              )}

            </div>

          </div>

        </div>

      )}

      <div className="bg-zinc-900 text-white rounded-3xl p-10">

        <h2 className="text-2xl font-bold mb-6">
          Ce que NOVA fera automatiquement
        </h2>

        <div className="grid md:grid-cols-2 gap-4 text-zinc-300">

          <div>
            • Lecture des PDF
          </div>

          <div>
            • Lecture des fichiers Excel
          </div>

          <div>
            • Lecture des documents Word
          </div>

          <div>
            • Identification des fournisseurs
          </div>

          <div>
            • Détection des produits
          </div>

          <div>
            • Détection des prix
          </div>

          <div>
            • Construction de la mémoire
          </div>

          <div>
            • Enrichissement de la connaissance
          </div>

        </div>

      </div>

    </div>

  );

}