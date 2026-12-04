import { useEffect, useState } from "react";

import type { WatchResult } from "../types/watch";

import { getWatch } from "../services/watchService";

export default function WatchView() {
  const [watch, setWatch] = useState<WatchResult | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;

    getWatch()
      .then((value) => {
        if (active) {
          setWatch(value);
          setError("");
        }
      })
      .catch((cause) => {
        if (active) {
          setError(
            cause instanceof Error
              ? cause.message
              : "Veille indisponible",
          );
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return (
      <Card title="Veille">
        Lecture des flux en cours...
      </Card>
    );
  }

  if (error || !watch) {
    return (
      <Card title="Veille">
        <div className="text-red-500">{error || "Veille indisponible."}</div>
      </Card>
    );
  }

  const own = watch.signals.filter((s) => s.our_business);
  const others = watch.signals.filter((s) => !s.our_business);

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div className="bg-gradient-to-r from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-10 shadow-2xl">
        <h1 className="text-5xl font-black">Veille</h1>

        <p className="text-zinc-300 mt-3">
          Ce qui bouge sur vos marches cette semaine.
        </p>

        <p className="text-zinc-400 text-sm mt-2">
          {watch.signals.length} signal(aux) retenu(s) -{" "}
          {watch.sources_tested.length} source(s) lue(s) -{" "}
          {watch.suppliers_checked ?? 0} fournisseur(s) surveille(s)
        </p>
      </div>

      {own.length > 0 && (
        <Card title={`Signaux qui vous concernent (${own.length})`}>
          <p className="text-zinc-500 text-sm mb-4">
            Ces articles mentionnent un fournisseur, une maison ou un
            client de votre portefeuille.
          </p>

          {own.map((signal) => (
            <Signal key={signal.rank} signal={signal} highlight />
          ))}
        </Card>
      )}

      {others.length > 0 && (
        <Card title={`Marche general (${others.length})`}>
          {others.map((signal) => (
            <Signal key={signal.rank} signal={signal} />
          ))}
        </Card>
      )}

      {watch.signals.length === 0 && (
        <Card title="Aucun signal">
          <p className="text-zinc-600">
            Aucun article ne correspond a vos mots-cles pour le moment.
          </p>
        </Card>
      )}

      {(watch.sources_failed.length > 0 || watch.errors.length > 0) && (
        <details className="bg-white rounded-3xl p-8 shadow-sm">
          <summary className="font-bold cursor-pointer">
            Sources injoignables et details techniques
          </summary>

          <div className="mt-4 space-y-2 text-sm text-zinc-600">
            {watch.sources_failed.length > 0 && (
              <p>
                Flux sans reponse : {watch.sources_failed.join(", ")}
              </p>
            )}

            {watch.errors.map((message, index) => (
              <div key={index} className="py-1">
                {message}
              </div>
            ))}

            <p className="pt-4 text-zinc-500">{watch.note}</p>
          </div>
        </details>
      )}
    </div>
  );
}

function Signal({
  signal,
  highlight,
}: {
  signal: {
    rank: number;
    title: string;
    link: string;
    date: string;
    summary: string;
    source: string;
    category: string;
    suppliers: string[];
    houses: string[];
  };
  highlight?: boolean;
}) {
  return (
    <div
      className={`py-4 border-b border-zinc-100 ${
        highlight ? "border-l-4 border-l-green-500 pl-4" : ""
      }`}
    >
      <div className="flex flex-wrap items-center gap-3 text-xs text-zinc-500 mb-2">
        <span className="px-2 py-1 rounded-full bg-zinc-100">
          {signal.source}
        </span>

        {signal.date && <span>{signal.date}</span>}

        {signal.category && <span>{signal.category}</span>}
      </div>

      <div className="font-semibold text-lg leading-snug mb-2">
        {signal.title}
      </div>

      {signal.summary && (
        <p className="text-sm text-zinc-600 mb-2">{signal.summary}</p>
      )}

      {(signal.suppliers.length > 0 || signal.houses.length > 0) && (
        <div className="text-sm text-green-700 mb-2">
          Concerne :{" "}
          {[...signal.suppliers, ...signal.houses].join(", ")}
        </div>
      )}

      {signal.link && (
        <a
          href={signal.link}
          target="_blank"
          rel="noreferrer"
          className="text-sm text-blue-600 hover:underline break-all"
        >
          {signal.source}
        </a>
      )}
    </div>
  );
}

function Card({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <div className="bg-white rounded-3xl p-8 shadow-sm">
      <h2 className="text-2xl font-bold mb-4">{title}</h2>
      {children}
    </div>
  );
}
