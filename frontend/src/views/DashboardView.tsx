import { useEffect, useState } from "react";

import type { ActionItem, ActionPlan } from "../types/actions";

import { getActionPlan } from "../services/actionsService";

interface DashboardViewProps {
  error?: string;
  onRefresh?: () => void;
}

const KIND_LABEL: Record<string, string> = {
  visite: "Visite",
  developpement: "Developpement",
  diversification: "Diversification",
  fidelisation: "Fidelisation",
};

export default function DashboardView({
  error,
  onRefresh,
}: DashboardViewProps) {
  const [plan, setPlan] = useState<ActionPlan | null>(null);
  const [loading, setLoading] = useState(true);
  const [failure, setFailure] = useState("");

  useEffect(() => {
    let active = true;

    getActionPlan()
      .then((value) => {
        if (active) {
          setPlan(value);
          setFailure("");
        }
      })
      .catch((cause) => {
        if (active) {
          setFailure(
            cause instanceof Error
              ? cause.message
              : "Backend injoignable",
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
  }, [onRefresh]);

  if (loading) {
    return (
      <div className="max-w-5xl mx-auto bg-white rounded-3xl p-10 shadow-lg">
        Analyse de vos documents...
      </div>
    );
  }

  if (failure || !plan) {
    return (
      <div className="max-w-5xl mx-auto bg-white rounded-3xl p-10 shadow-lg">
        <h1 className="text-4xl font-black mb-4">NOVA Brain</h1>

        <div className="text-red-500 font-medium mb-6">
          {failure || error || "Backend injoignable."}
        </div>

        <p className="text-zinc-600 mb-4">
          Verifiez que le backend tourne sur
          http://127.0.0.1:8000 :
        </p>

        <pre className="bg-zinc-950 text-zinc-100 rounded-2xl p-5 text-sm overflow-x-auto">
          python -m uvicorn backend.api.main:app --reload
        </pre>

        {onRefresh && (
          <button
            onClick={onRefresh}
            className="mt-6 px-6 py-4 rounded-2xl bg-blue-600 text-white hover:bg-blue-700 transition"
          >
            Reessayer
          </button>
        )}
      </div>
    );
  }

  if (plan.total_actions === 0) {
    return (
      <div className="max-w-5xl mx-auto space-y-8">
        <div className="bg-gradient-to-br from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-16 shadow-2xl">
          <h1 className="text-6xl font-black tracking-tight mb-10">
            NOVA Brain
          </h1>

          <h2 className="text-4xl font-bold mb-6">
            Importez vos dossiers pour demarrer.
          </h2>

          <p className="text-xl text-zinc-300 leading-relaxed">
            NOVA lit vos Excel, PDF, Word et catalogues, construit sa
            memoire commerciale, puis vous dit quoi faire. Aucune
            action ne peut etre produite tant qu'aucun document n'est
            present.
          </p>
        </div>

        <div className="bg-white rounded-3xl p-10 shadow-sm">
          <h2 className="text-2xl font-bold mb-6">
            Comment proceder
          </h2>

          <ol className="space-y-4 text-zinc-700 list-decimal list-inside">
            <li>Ouvrez l'onglet Import.</li>
            <li>
              Selectionnez un dossier metier complet ou un document
              isole.
            </li>
            <li>Lancez l'analyse : NOVA construit sa memoire.</li>
            <li>
              Revenez ici : votre plan d'action de la semaine
              apparaitra.
            </li>
          </ol>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <div className="bg-gradient-to-r from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-10 shadow-2xl">
        <h1 className="text-5xl font-black">NOVA Brain</h1>

        <p className="text-zinc-300 mt-3">
          Ce qu'il faut faire cette semaine.
        </p>

        {plan.reference_period && (
          <p className="text-zinc-400 text-sm mt-2">
            Derniere periode analysee : {plan.reference_period}
            {plan.aliases_declared
              ? ` - ${plan.aliases_declared} rapprochements declares`
              : ""}
          </p>
        )}
      </div>

      <div className="grid md:grid-cols-2 xl:grid-cols-4 gap-5">
        <Stat
          title="Actions identifiees"
          value={plan.total_actions}
        />

        <Stat
          title="Priorite haute"
          value={plan.priority_count}
        />

        <Stat
          title="Visites a programmer"
          value={plan.kind_counts.visite ?? 0}
        />

        <Stat
          title="Potentiel de la semaine"
          value={formatMoney(plan.estimated_potential)}
          highlight
        />
      </div>

      <div className="space-y-5">
        <h2 className="text-2xl font-black text-zinc-800">
          {plan.week.label} - vos 5 priorites
        </h2>

        {plan.week.actions.map((action) => (
          <ActionCard key={action.rank} action={action} />
        ))}
      </div>

      {!plan.portfolio_declared && (
        <div className="bg-amber-50 border border-amber-200 rounded-3xl p-8">
          <h2 className="text-xl font-bold text-amber-800 mb-3">
            Portefeuille non declare
          </h2>

          <p className="text-amber-800">
            NOVA ne sait pas encore quels fournisseurs vous
            representez. Ajoutez une colonne <strong>Role</strong> dans
            l'onglet "Referentiel fournisseurs" de votre classeur,
            avec <code>represente</code> pour vos marques :
            celles-ci remonteront en priorite haute meme si leur CA est
            faible.
          </p>
        </div>
      )}

      {(plan.pending_merges?.length ?? 0) > 0 && (
        <div className="bg-white rounded-3xl p-8 shadow-sm">
          <h2 className="text-xl font-bold mb-4">
            Rapprochements a valider
          </h2>

          <p className="text-zinc-600 mb-4">
            NOVA hesite entre ces libelles. Ajoutez la paire dans votre
            referentiel pour trancher.
          </p>

          {plan.pending_merges?.map((pair, index) => (
            <div
              key={index}
              className="py-3 border-b border-zinc-100 text-sm"
            >
              <span className="font-semibold">{pair.alias}</span>
              {" vers "}
              <span>{pair.canonical}</span>{" "}
              <span className="text-zinc-400">
                (similarite {pair.ratio})
              </span>
            </div>
          ))}
        </div>
      )}

      {(plan.merged?.length ?? 0) > 0 && (
        <details className="bg-white rounded-3xl p-8 shadow-sm">
          <summary className="font-bold cursor-pointer">
            {plan.merged?.length} libelles consolides
          </summary>

          <div className="mt-4 space-y-2">
            {plan.merged?.map((row, index) => (
              <div
                key={index}
                className="text-sm py-2 border-b border-zinc-100"
              >
                <span className="text-zinc-500">{row.alias}</span>
                {" vers "}
                <span className="font-medium">{row.canonical}</span>
              </div>
            ))}
          </div>
        </details>
      )}
    </div>
  );
}

function ActionCard({ action }: { action: ActionItem }) {
  const kind = KIND_LABEL[action.kind] ?? action.kind;

  return (
    <div className="bg-white rounded-3xl p-8 shadow-sm border-l-4 border-blue-600">
      <div className="flex flex-wrap items-center gap-3 mb-4">
        <span className="w-9 h-9 rounded-full bg-blue-600 text-white flex items-center justify-center font-black">
          {action.rank}
        </span>

        <span
          className={`px-3 py-1 rounded-full text-xs font-semibold ${priorityClass(
            action.priority,
          )}`}
        >
          {action.priority}
        </span>

        <span className="px-3 py-1 rounded-full text-xs bg-zinc-100 text-zinc-700">
          {kind}
        </span>

        <span className="text-sm text-zinc-500">
          a faire avant le {action.due_label}
        </span>
      </div>

      <h3 className="text-2xl font-bold mb-3">
        {action.title}
      </h3>

      <div className="space-y-3 text-zinc-700">
        <p>
          <span className="font-semibold text-zinc-900">
            Pourquoi :{" "}
          </span>
          {action.why}
        </p>

        <p>
          <span className="font-semibold text-zinc-900">
            Ce qu'il faut faire :{" "}
          </span>
          {action.gesture}
        </p>

        <p>
          <span className="font-semibold text-zinc-900">
            Argument :{" "}
          </span>
          {action.argument}
        </p>
      </div>

      <div className="mt-5 pt-5 border-t border-zinc-100 text-zinc-900">
        Gain estime :{" "}
        <span className="font-black">
          {formatMoney(action.potential)}
        </span>
      </div>
    </div>
  );
}

function priorityClass(priority: string) {
  if (priority === "haute") {
    return "bg-red-100 text-red-700";
  }

  if (priority === "moyenne") {
    return "bg-amber-100 text-amber-700";
  }

  return "bg-zinc-100 text-zinc-600";
}

function formatMoney(value: number) {
  return `${value.toLocaleString("fr-FR", {
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  })} EUR`;
}

function Stat({
  title,
  value,
  highlight,
}: {
  title: string;
  value: string | number;
  highlight?: boolean;
}) {
  return (
    <div
      className={`rounded-3xl p-6 shadow-sm ${
        highlight ? "bg-green-50" : "bg-white"
      }`}
    >
      <div className="text-zinc-500 text-sm">{title}</div>

      <div
        className={`text-3xl font-black mt-2 ${
          highlight ? "text-green-700" : ""
        }`}
      >
        {value}
      </div>
    </div>
  );
}
