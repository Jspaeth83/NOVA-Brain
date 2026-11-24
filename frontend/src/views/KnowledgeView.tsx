import { useEffect, useState } from "react";

import type { KnowledgeSummary } from "../types/knowledge";

import { getKnowledgeSummary } from "../services/knowledgeService";

export default function KnowledgeView() {

    const [summary, setSummary] =
        useState<KnowledgeSummary | null>(
            null
        );

    useEffect(() => {

        getKnowledgeSummary()
            .then(setSummary);

    }, []);

    if (!summary) {

        return (

            <div className="max-w-7xl mx-auto">

                <div className="bg-white rounded-3xl p-8 shadow-sm">

                    Chargement...

                </div>

            </div>

        );
    }

    return (

        <div className="max-w-7xl mx-auto">

            <div className="mb-8">

                <h1 className="text-4xl font-bold">
                    Base de Connaissances
                </h1>

                <p className="text-zinc-500 mt-2">
                    Ce que NOVA Brain connaît actuellement
                </p>

            </div>

            <div className="grid grid-cols-5 gap-4">

                <KnowledgeCard
                    title="Fournisseurs"
                    value={summary.suppliers}
                />

                <KnowledgeCard
                    title="Documents"
                    value={summary.documents}
                />

                <KnowledgeCard
                    title="Produits"
                    value={summary.products}
                />

                <KnowledgeCard
                    title="Offres"
                    value={summary.offers}
                />

                <KnowledgeCard
                    title="Contacts"
                    value={summary.contacts}
                />

            </div>

        </div>

    );
}

function KnowledgeCard({
    title,
    value,
}: {
    title: string;
    value: number;
}) {

    return (

        <div className="bg-white rounded-3xl p-6 shadow-sm">

            <div className="text-zinc-500 text-sm">
                {title}
            </div>

            <div className="text-4xl font-bold mt-3">
                {value}
            </div>

        </div>

    );
}