import { useEffect, useState } from "react";

import type { ActionItem, ActionPlan } from "../types/actions";

import { getActionPlan } from "../services/actionsService";

const KIND_LABEL: Record<string, string> = {
  visite: "Visite",
  developpement: "Developpement",
  diversification: "Diversification",
  fidelisation: "Fidelisation",
};

export default function ActionsView() {
  const [plan, setPlan] = useState<ActionPlan | null>(null);
  const [error, setError] = useState("");
  const [showAll, setShowAll] = useState(false);

  useEffect(() => {
    let active = true;

    getActionPlan()
      .then((value) => {
        if (active) {
          setPlan(value);
          setError("");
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

  if (error) {
    return (
      <div className="max-w-5xl mx-auto bg-white rounded-3xl p-10 shadow-sm">
        <h1 className="text-4xl font-black mb-4">Plan d'action</h1>
        <div className="text-red-500">{error}</div>
      </div>
    );
  }

  if (!plan) {
    return (
      <div className="max-w-5xl mx-auto bg-white rounded-3xl p-10 shadow-sm">
        Chargement du plan d'action...
      </div>
    );
  }

  if (plan.total_actions === 0) {
    return (
      <div className="max-w-5xl mx-auto space-y-8">
        <div className="bg-gradient-to-br from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-16 shadow-2xl">
          <h1 className="text-5xl font-black mb-8">Plan d'action</h1>

          <h2 className="text-3xl font-bold mb-6">
            Aucune action pour le moment.
          </h2>

          <p className="text-xl text-zinc-300">
            Importez vos documents metier : NOVA en tirera des
            priorites concretes, une fois les relations clients et
            fournisseurs etablies.
          </p>
        </div>
      </div>
    );
  }

  const displayed = showAll
    ? plan.all_actions
    : plan.week.actions;

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <div className="bg-gradient-to-r from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-10 shadow-2xl">
        <h1 className="text-5xl font-black">Plan d'action</h1>

        <p className="text-zinc-300 mt-3">
          {plan.total_actions} action(s) identifiee(s) -{" "}
          {plan.priority_count} en priorite haute.
        </p>

        {plan.reference_period && (
          <p className="text-zinc-400 text-sm mt-2">
            Derniere periode analysee : {plan.reference_period}
          </p>
        )}
      </div>

      <div className="grid md:grid-cols-3 gap-5">
        <Stat
          title="Potentiel des 5 priorites"
          value={formatMoney(plan.estimated_potential)}
          highlight
        />

        <Stat
          title="Visites a programmer"
          value={plan.kind_counts.visite ?? 0}
        />

        <Stat
          title="Actions de developpement"
          value={plan.kind_counts.developpement ?? 0}
        />
      </div>

      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-black text-zinc-800">
          {showAll
            ? "Toutes les actions"
            : `${plan.week.label} - vos 5 priorites`}
        </h2>

        <button
          onClick={() => setShowAll((value) => !value)}
          className="px-5 py-3 rounded-2xl bg-zinc-900 text-white hover:bg-zinc-800 transition text-sm"
        >
          {showAll
            ? "Voir les 5 priorites"
            : `Voir les ${plan.total_actions} actions`}
        </button>
      </div>

      <div className="space-y-5">
        {displayed.map((action) => (
          <ActionCard key={action.rank} action={action} />
        ))}
      </div>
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
