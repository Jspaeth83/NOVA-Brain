import {
  AlertTriangle,
  Lightbulb,
  Target,
  TrendingUp,
} from "lucide-react";

import type { ReactNode } from "react";

import type { BrainAnalysis } from "../types/brain";

interface DashboardViewProps {
  data: BrainAnalysis | null;
  error?: string;
  onRefresh?: () => void;
}

export default function DashboardView({
  data,
  error,
  onRefresh,
}: DashboardViewProps) {

  if (!data) {

    return (

      <div className="max-w-7xl mx-auto">

        <div className="bg-white rounded-3xl p-10 shadow-lg">

          <h1 className="text-4xl font-black mb-4">
            NOVA Brain
          </h1>

          <div className="text-red-500 font-medium mb-6">
            {error ||
              "Impossible de joindre le backend."}
          </div>

          <div className="text-zinc-600 space-y-3">

            <p>
              Verifiez que le backend FastAPI tourne
              sur http://127.0.0.1:8000 :
            </p>

            <pre className="bg-zinc-950 text-zinc-100 rounded-2xl p-5 text-sm overflow-x-auto">
              python -m uvicorn backend.api.main:app --reload
            </pre>

          </div>

          {onRefresh && (
            <button
              onClick={onRefresh}
              className="mt-6 px-6 py-4 rounded-2xl bg-blue-600 text-white hover:bg-blue-700 transition"
            >
              Reessayer
            </button>
          )}

        </div>

      </div>

    );

  }

  const startup = data.home?.startup;

  if (startup?.mode === "startup") {

    return (

      <div className="max-w-5xl mx-auto space-y-8">

        <div className="bg-gradient-to-br from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-16 shadow-2xl border border-zinc-800">

          <h1 className="text-6xl font-black tracking-tight mb-12">
            NOVA Brain
          </h1>

          <h2 className="text-4xl font-bold mb-8">
            Commencez par importer un premier
            dossier metier.
          </h2>

          <p className="text-xl text-zinc-300 leading-relaxed">
            NOVA analysera automatiquement les
            documents, identifiera les fournisseurs,
            produits, tarifs, catalogues et
            construira sa memoire commerciale.
          </p>

        </div>

        <div className="bg-zinc-900 text-white rounded-3xl p-10 border border-zinc-800">

          <h2 className="text-3xl font-bold mb-8">
            Mise en service
          </h2>

          <div className="space-y-6">

            {startup.steps?.map((step) => (

              <div
                key={step.step}
                className="flex items-center gap-5"
              >

                <span className="text-blue-400 font-black">
                  {step.step}
                </span>

                <div className="font-semibold text-lg">
                  {step.title}
                </div>

              </div>

            ))}

          </div>

        </div>

      </div>

    );

  }

  const sales = data.home?.sales;

  const summary = data.resume_executif;

  const insights = data.home?.insight;

  const determinants = sales?.supplier_dependency ?? [];

  const major = determinants.filter(
    (row) => row.share >= 20,
  );

  return (

    <div className="max-w-7xl mx-auto space-y-6">

      <div className="bg-gradient-to-r from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-10 shadow-2xl">

        <h1 className="text-5xl font-black">
          NOVA Brain
        </h1>

        <p className="text-zinc-300 mt-3">
          {data.home?.message?.message ||
            "Analyse commerciale"}
        </p>

        {sales?.reference_period && (
          <p className="text-zinc-400 text-sm mt-2">
            Periode de reference des analyses :{" "}
            {sales.reference_period}
          </p>
        )}

      </div>

      <div className="grid md:grid-cols-2 xl:grid-cols-4 gap-5">

        <MetricCard
          title="Clients"
          value={summary?.clients ?? 0}
        />

        <MetricCard
          title="Fournisseurs"
          value={summary?.suppliers ?? 0}
        />

        <MetricCard
          title="Lignes de vente"
          value={sales?.transactions ?? 0}
        />

        <MetricCard
          title="Mois couverts"
          value={sales?.period_count ?? 0}
        />

      </div>

      <div className="grid md:grid-cols-3 gap-5">

        <MetricCard
          title="CA reel"
          value={formatMoney(summary?.revenue ?? 0)}
        />

        <MetricCard
          title="Commissions reelles"
          value={formatMoney(
            summary?.commission ?? 0,
          )}
        />

        <MetricCard
          title="Taux moyen"
          value={`${(sales?.commission_rate ?? 0).toFixed(2)} %`}
        />

      </div>

      <div className="grid lg:grid-cols-3 gap-6">

        <InfoCard title="Priorite" icon={<Target />}>

          <div className="font-semibold">
            {data.home?.priority?.title ||
              "Aucune priorite"}
          </div>

          <div className="text-zinc-500 mt-2">
            {data.home?.priority?.message ||
              "Aucune action disponible"}
          </div>

        </InfoCard>

        <InfoCard
          title="Opportunites"
          icon={<Lightbulb />}
        >

          {sales?.opportunities?.length ? (

            sales.opportunities
              .slice(0, 5)
              .map((item, index) => (

                <div
                  key={index}
                  className="py-3 border-b border-zinc-100"
                >

                  <div className="font-semibold">
                    {item.title}
                  </div>

                  <div className="text-sm text-zinc-500">
                    {item.detail}
                  </div>

                </div>

              ))

          ) : (

            <div className="text-zinc-500">
              Aucune opportunite detectee.
            </div>

          )}

        </InfoCard>

        <InfoCard
          title="Insights"
          icon={<TrendingUp />}
        >

          {insights?.insights?.length ? (

            insights.insights.map((item, index) => (

              <div
                key={index}
                className="py-3 border-b border-zinc-100 text-sm"
              >
                {item}
              </div>

            ))

          ) : (

            <div className="text-zinc-500">
              Aucun insight disponible.
            </div>

          )}

        </InfoCard>

      </div>

      <div className="grid lg:grid-cols-2 gap-6">

        <RankCard
          title="Top clients"
          rows={(sales?.top_clients ?? []).map(
            (row) => ({
              label: row.client ?? "",
              revenue: row.revenue,
              share: row.share,
            }),
          )}
        />

        <RankCard
          title="Top fournisseurs"
          rows={(sales?.top_suppliers ?? []).map(
            (row) => ({
              label: row.supplier ?? "",
              revenue: row.revenue,
              share: row.share,
            }),
          )}
        />

      </div>

      <div className="bg-white rounded-3xl p-8 shadow-sm">

        <div className="flex items-center gap-3 mb-6">

          <AlertTriangle size={22} />

          <h2 className="text-2xl font-bold">
            Alertes
          </h2>

        </div>

        {data.home?.alerts?.length ? (

          data.home.alerts.map((alert, index) => (

            <div
              key={index}
              className={`border-l-4 p-4 rounded-xl mb-4 ${levelClass(
                alert.level,
              )}`}
            >

              <div className="font-semibold">
                {alert.title}
              </div>

              <div className="text-sm text-zinc-600">
                {alert.message}
              </div>

            </div>

          ))

        ) : (

          <div className="text-zinc-500">
            Aucune alerte active.
          </div>

        )}

      </div>

      <div className="bg-white rounded-3xl p-8 shadow-sm">

        <h2 className="text-2xl font-bold mb-2">
          Dependance fournisseur
        </h2>

        <p className="text-zinc-500 text-sm mb-6">
          Part de chaque fournisseur dans le CA total.
          Au dela de 40 %, la dependance est critique.
        </p>

        {determinants.length ? (

          <div className="space-y-3">

            {determinants.map((row, index) => (

              <div
                key={index}
                className="flex items-center gap-4"
              >

                <div className="w-56 font-medium truncate">
                  {row.supplier}
                </div>

                <div className="flex-1 bg-zinc-100 rounded-full h-3">

                  <div
                    className={`h-3 rounded-full ${barClass(
                      row.share,
                    )}`}
                    style={{
                      width: `${Math.min(
                        100,
                        row.share,
                      )}%`,
                    }}
                  />

                </div>

                <div className="w-52 text-right text-sm text-zinc-600">
                  {formatMoney(row.revenue)}
                  {" - "}
                  {row.share.toFixed(1)} %
                  {" - "}
                  {row.client_count} client(s)
                </div>

              </div>

            ))}

          </div>

        ) : (

          <div className="text-zinc-500">
            Aucune repartition disponible.
          </div>

        )}

        {major.length > 0 && (

          <div className="mt-6 p-5 rounded-2xl bg-red-50 border border-red-200 text-red-700">
            {major.length} fournisseur(s) depassent 20 % du CA.
            La concentration est le premier risque de
            l'activite.
          </div>

        )}

      </div>

      <div className="bg-white rounded-3xl p-8 shadow-sm">

        <h2 className="text-2xl font-bold mb-6">
          Risques detectes
        </h2>

        {sales?.risks?.length ? (

          <div className="space-y-3">

            {sales.risks.map((risk, index) => (

              <div
                key={index}
                className={`border-l-4 p-4 rounded-xl ${levelClass(
                  risk.severity === "critique"
                    ? "danger"
                    : "warning",
                )}`}
              >

                <div className="font-semibold">
                  {risk.title}
                </div>

                <div className="text-sm text-zinc-600">
                  {risk.detail}
                </div>

              </div>

            ))}

          </div>

        ) : (

          <div className="text-zinc-500">
            Aucun risque detecte.
          </div>

        )}

      </div>

    </div>

  );

}

function levelClass(level: string) {

  if (level === "danger") {
    return "border-red-500 bg-red-50";
  }

  if (level === "warning") {
    return "border-amber-500 bg-amber-50";
  }

  if (level === "success") {
    return "border-green-500 bg-green-50";
  }

  return "border-blue-500 bg-blue-50";

}

function barClass(share: number) {

  if (share >= 40) {
    return "bg-red-500";
  }

  if (share >= 25) {
    return "bg-amber-500";
  }

  if (share >= 15) {
    return "bg-blue-500";
  }

  return "bg-zinc-400";

}

function formatMoney(value: number) {

  return `${value.toLocaleString("fr-FR", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })} EUR`;

}

function RankCard({
  title,
  rows,
}: {
  title: string;
  rows: { label: string; revenue: number; share: number }[];
}) {

  return (

    <div className="bg-white rounded-3xl p-8 shadow-sm">

      <h2 className="text-2xl font-bold mb-6">
        {title}
      </h2>

      {rows.length ? (

        <div className="space-y-3">

          {rows.map((row, index) => (

            <div
              key={`${row.label}-${index}`}
              className="flex justify-between border-b border-zinc-100 pb-2"
            >

              <span className="font-medium truncate">
                {row.label}
              </span>

              <span className="text-zinc-600 text-sm">
                {formatMoney(row.revenue)}
                {" - "}
                {row.share.toFixed(1)} %
              </span>

            </div>

          ))}

        </div>

      ) : (

        <div className="text-zinc-500">
          Aucune donnee de vente.
        </div>

      )}

    </div>

  );

}

function MetricCard({
  title,
  value,
}: {
  title: string;
  value: string | number;
}) {

  return (

    <div className="bg-white rounded-3xl p-6 shadow-sm hover:shadow-lg transition">

      <div className="text-zinc-500 text-sm">
        {title}
      </div>

      <div className="text-3xl font-black mt-2">
        {value}
      </div>

    </div>

  );

}

function InfoCard({
  title,
  icon,
  children,
}: {
  title: string;
  icon: ReactNode;
  children: ReactNode;
}) {

  return (

    <div className="bg-white rounded-3xl p-6 shadow-sm">

      <div className="flex items-center gap-3 mb-5">

        {icon}

        <h2 className="text-xl font-bold">
          {title}
        </h2>

      </div>

      {children}

    </div>

  );

}
