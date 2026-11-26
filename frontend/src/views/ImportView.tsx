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
            null,
        );

    async function handleScan() {

        if (!folderPath.trim()) {

            setError(
                "Veuillez saisir un chemin de dossier.",
            );

            return;

        }

        try {

            setLoading(true);
            setError("");

            const response =
                await scanFolder(
                    folderPath,
                );

            setResult(
                response,
            );

        } catch {

            setError(
                "Impossible d'analyser le dossier.",
            );

        } finally {

            setLoading(false);

        }

    }

    return (

        <div className="max-w-7xl mx-auto">

            <div className="mb-8">

                <h1 className="text-4xl font-bold">
                    Import Fournisseurs
                </h1>

                <p className="text-zinc-500 mt-2">
                    Construction automatique de la base de connaissances NOVA Brain
                </p>

            </div>

            <div className="bg-white rounded-3xl p-8 shadow-sm">

                <div className="mb-8">

                    <label className="block text-sm font-semibold mb-2">
                        Chemin du dossier fournisseur
                    </label>

                    <input
                        type="text"
                        value={folderPath}
                        onChange={(e) =>
                            setFolderPath(
                                e.target.value,
                            )
                        }
                        placeholder="C:\Documents\Fournisseurs\Sir Chill Gin"
                        className="w-full border border-zinc-300 rounded-xl px-4 py-3"
                    />

                </div>

                <div className="border-2 border-dashed border-zinc-300 rounded-3xl p-12 text-center">

                    <div className="text-6xl mb-4">
                        📁
                    </div>

                    <h3 className="text-xl font-semibold mb-2">
                        Analyse fournisseur
                    </h3>

                    <p className="text-zinc-500 mb-6">
                        PDF, Excel, Word, catalogues,
                        tarifs et documentations commerciales.
                    </p>

                    <button
                        onClick={
                            handleScan
                        }
                        disabled={
                            loading
                        }
                        className="bg-zinc-900 text-white px-6 py-3 rounded-xl hover:bg-zinc-800 disabled:opacity-50"
                    >

                        {loading
                            ? "Analyse..."
                            : "Analyser le dossier"}

                    </button>

                </div>

                {error && (

                    <div className="mt-6 p-4 rounded-xl bg-red-50 text-red-600">

                        {error}

                    </div>

                )}

                {result && (

                    <div className="mt-8">

                        <div className="bg-green-50 border border-green-200 rounded-2xl p-6 mb-6">

                            <h3 className="text-xl font-bold mb-2">

                                Analyse terminée

                            </h3>

                            <div>

                                Fournisseur :
                                {" "}
                                {result.supplier}

                            </div>

                            <div>

                                Documents détectés :
                                {" "}
                                {result.documents_count}

                            </div>

                        </div>

                        <div className="bg-zinc-50 rounded-2xl p-6">

                            <h3 className="font-semibold mb-4">

                                Documents détectés

                            </h3>

                            <div className="space-y-2">

                                {result.documents.map(
                                    (
                                        document,
                                        index,
                                    ) => (

                                        <div
                                            key={
                                                index
                                            }
                                            className="bg-white rounded-lg p-3 border border-zinc-200"
                                        >

                                            <div className="font-medium">

                                                {document.name}

                                            </div>

                                            <div className="text-sm text-zinc-500">

                                                {document.extension}

                                            </div>

                                        </div>

                                    ),
                                )}

                            </div>

                        </div>

                    </div>

                )}

                <div className="mt-8 p-6 bg-zinc-50 rounded-2xl">

                    <h3 className="font-semibold mb-3">

                        Processus NOVA Brain

                    </h3>

                    <ul className="space-y-2 text-zinc-600">

                        <li>
                            1. Import du dossier fournisseur
                        </li>

                        <li>
                            2. Lecture PDF / Excel / Word
                        </li>

                        <li>
                            3. Extraction des offres
                        </li>

                        <li>
                            4. Détection EAN13
                        </li>

                        <li>
                            5. Détection prix
                        </li>

                        <li>
                            6. Construction de la base de connaissances
                        </li>

                    </ul>

                </div>

            </div>

        </div>

    );

}