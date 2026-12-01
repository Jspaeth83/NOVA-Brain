import { useEffect, useState } from "react";

import type { KnowledgeSummary } from "../types/knowledge";

import { getKnowledgeSummary } from "../services/knowledgeService";

export default function KnowledgeView() {
  const [summary, setSummary] =
    useState<KnowledgeSummary | null>(
      null
    );

  useEffect(() => {
    getKnowledgeSummary().then(
      setSummary
    );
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
    <div className="max-w-7xl mx-auto space-y-8">

      <div className="bg-gradient-to-r from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-10 shadow-2xl">

        <h1 className="text-5xl font-black mb-4">
          Connaissances
        </h1>

        <p className="text-zinc-300">
          Ce que NOVA Brain connaît actuellement.
        </p>

      </div>

      <div className="grid xl:grid-cols-5 md:grid-cols-2 gap-5">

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

      <div className="bg-white rounded-3xl p-8 shadow-sm">

        <h2 className="text-2xl font-bold mb-6">
          Mémoire NOVA
        </h2>

        <div className="space-y-4 text-zinc-600">

          <p>
            NOVA construit automatiquement sa connaissance à partir
            des documents importés.
          </p>

          <p>
            Les fournisseurs, produits, offres,
            contacts et documents détectés deviennent
            progressivement une mémoire exploitable
            par le moteur d'analyse.
          </p>

        </div>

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
    <div className="bg-white rounded-3xl p-6 shadow-sm hover:shadow-lg transition">

      <div className="text-zinc-500 text-sm">
        {title}
      </div>

      <div className="text-4xl font-black mt-3">
        {value}
      </div>

    </div>
  );
}