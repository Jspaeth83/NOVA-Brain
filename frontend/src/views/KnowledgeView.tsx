import { useEffect, useState } from "react";

import type { KnowledgeSummary } from "../types/knowledge";

import { getKnowledgeSummary } from "../services/knowledgeService";

export default function KnowledgeView() {

  const [summary, setSummary] =
    useState<KnowledgeSummary | null>(null);

  const [error, setError] = useState("");

  useEffect(() => {

    let active = true;

    getKnowledgeSummary()
      .then((value) => {

        if (active) {
          setSummary(value);
        }

      })
      .catch((cause) => {

        if (active) {

          setError(
            cause instanceof Error
              ? cause.message
              : "Backend injoignable",
          );

        }

      });

    return () => {
      active = false;
    };

  }, []);

  if (!summary) {

    return (

      <div className="max-w-7xl mx-auto">

        <div className="bg-white rounded-3xl p-8 shadow-sm">

          {error || "Chargement..."}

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
          Ce que NOVA Brain connait actuellement.
        </p>

      </div>

      <div className="grid xl:grid-cols-5 md:grid-cols-2 gap-5">

        <KnowledgeCard
          title="Fournisseurs"
          value={summary.suppliers}
        />

        <KnowledgeCard
          title="Clients"
          value={summary.clients}
        />

        <KnowledgeCard
          title="Produits"
          value={summary.products}
        />

        <KnowledgeCard
          title="Lignes de vente"
          value={summary.sales}
        />

        <KnowledgeCard
          title="Commissions"
          value={summary.commission}
          money
        />

      </div>

      <div className="bg-white rounded-3xl p-8 shadow-sm">

        <h2 className="text-2xl font-bold mb-6">
          Memoire NOVA
        </h2>

        <div className="space-y-4 text-zinc-600">

          <p>
            CA reel identifie :
            {" "}
            <span className="font-semibold text-zinc-900">
              {summary.revenue.toLocaleString(
                "fr-FR",
                {
                  minimumFractionDigits: 2,
                  maximumFractionDigits: 2,
                },
              )}{" "}
              EUR
            </span>
          </p>

          <p>
            NOVA construit automatiquement sa
            connaissance a partir des documents
            importes (clients, fournisseurs,
            CA, commissions).
          </p>

        </div>

      </div>

    </div>

  );

}

function KnowledgeCard({
  title,
  value,
  money,
}: {
  title: string;
  value: number;
  money?: boolean;
}) {

  return (

    <div className="bg-white rounded-3xl p-6 shadow-sm hover:shadow-lg transition">

      <div className="text-zinc-500 text-sm">
        {title}
      </div>

      <div className="text-3xl font-black mt-3">
        {money
          ? value.toLocaleString("fr-FR", {
              minimumFractionDigits: 2,
              maximumFractionDigits: 2,
            })
          : value}
      </div>

    </div>

  );

}
