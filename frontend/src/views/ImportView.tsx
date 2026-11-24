import { useState } from "react";

export default function ImportView() {

    const [supplierName, setSupplierName] =
        useState("");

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

                        Nom fournisseur

                    </label>

                    <input
                        type="text"
                        value={supplierName}
                        onChange={(e) =>
                            setSupplierName(
                                e.target.value
                            )
                        }
                        placeholder="Ex : GSA"
                        className="w-full border border-zinc-300 rounded-xl px-4 py-3"
                    />

                </div>

                <div className="border-2 border-dashed border-zinc-300 rounded-3xl p-12 text-center">

                    <div className="text-6xl mb-4">
                        📁
                    </div>

                    <h3 className="text-xl font-semibold mb-2">

                        Dossier Fournisseur

                    </h3>

                    <p className="text-zinc-500 mb-6">

                        PDF, Excel, Word, catalogues,
                        tarifs et documentations commerciales.

                    </p>

                    <button
                        className="bg-zinc-900 text-white px-6 py-3 rounded-xl hover:bg-zinc-800"
                    >

                        Sélectionner un dossier

                    </button>

                </div>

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