import {
  CheckCircle2,
  Target,
  TrendingUp,
  Lightbulb,
  AlertTriangle,
} from "lucide-react";

import type { BrainAnalysis } from "../types/brain";

interface DashboardViewProps {
  data: BrainAnalysis;
}

export default function DashboardView({
  data,
}: DashboardViewProps) {

  const startup = data.home?.startup;

  if (startup?.mode === "startup") {

    return (

      <div className="max-w-5xl mx-auto space-y-8">

        <div className="bg-gradient-to-br from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-16 shadow-2xl border border-zinc-800">

          <h1 className="text-6xl font-black tracking-tight mb-12">
            NOVA Brain
          </h1>

          <h2 className="text-4xl font-bold mb-8">
            Commencez par importer un premier dossier métier.
          </h2>

          <p className="text-xl text-zinc-300 leading-relaxed">
            NOVA analysera automatiquement les documents,
            identifiera les fournisseurs, produits,
            tarifs, catalogues, contrats et construira
            sa mémoire commerciale.
          </p>

        </div>

        <div className="bg-zinc-900 text-white rounded-3xl p-10 border border-zinc-800">

          <h2 className="text-3xl font-bold mb-8">
            Mise en service
          </h2>

          <div className="space-y-6">

            {startup.steps?.map(
              (step: any) => (

                <div
                  key={step.step}
                  className="flex items-center gap-5"
                >

                  <CheckCircle2
                    className="text-blue-400"
                    size={24}
                  />

                  <div>

                    <div className="font-semibold text-lg">
                      Étape {step.step}
                    </div>

                    <div className="text-zinc-400">
                      {step.title}
                    </div>

                  </div>

                </div>

              )
            )}

          </div>

        </div>

      </div>

    );

  }

  const summary =
    data.resume_executif;

  return (

    <div className="max-w-7xl mx-auto space-y-6">

      <div className="bg-gradient-to-r from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-10 shadow-2xl">

        <h1 className="text-5xl font-black">
          NOVA Brain
        </h1>

      </div>

      <div className="grid md:grid-cols-2 xl:grid-cols-4 gap-5">

        <MetricCard
          title="Clients"
          value={
            summary?.clients ?? 0
          }
        />

        <MetricCard
          title="Fournisseurs"
          value={
            summary?.suppliers ?? 0
          }
        />

        <MetricCard
          title="Opportunités"
          value={
            summary?.opportunities ?? 0
          }
        />

        <MetricCard
          title="Produits"
          value={
            data.home?.summary?.metrics?.products ?? 0
          }
        />

      </div>

      <div className="grid md:grid-cols-2 gap-5">

        <MetricCard
          title="CA"
          value={`${summary?.revenue ?? 0} €`}
        />

        <MetricCard
          title="Commissions"
          value={`${summary?.commission ?? 0} €`}
        />

      </div>

      <div className="grid lg:grid-cols-3 gap-6">

        <InfoCard
          title="Priorité"
          icon={<Target />}
        >

          <div className="font-semibold">

            {data.priorite_1?.title ??
              "Aucune priorité"}

          </div>

          <div className="text-zinc-500 mt-2">

            {data.priorite_1?.reason ??
              "Aucune action disponible"}

          </div>

        </InfoCard>

        <InfoCard
          title="Recommandations"
          icon={<Lightbulb />}
        >

          {data.recommendations?.length ? (

            data.recommendations
              .slice(0, 5)
              .map(
                (
                  item,
                  index,
                ) => (

                  <div
                    key={index}
                    className="py-3 border-b border-zinc-100"
                  >

                    <div className="font-semibold">
                      {item.title}
                    </div>

                    <div className="text-sm text-zinc-500">
                      {item.reason}
                    </div>

                  </div>

                )
              )

          ) : (

            <div className="text-zinc-500">
              Aucune recommandation.
            </div>

          )}

        </InfoCard>

        <InfoCard
          title="Marché"
          icon={<TrendingUp />}
        >

          {data.market_signals?.length ? (

            data.market_signals.map(
              (
                signal,
                index,
              ) => (

                <div
                  key={index}
                  className="py-3 border-b border-zinc-100"
                >

                  <div className="font-semibold">
                    {signal.title}
                  </div>

                </div>

              )
            )

          ) : (

            <div className="text-zinc-500">
              Aucun signal disponible.
            </div>

          )}

        </InfoCard>

      </div>

      <div className="bg-white rounded-3xl p-8 shadow-sm">

        <div className="flex items-center gap-3 mb-6">

          <AlertTriangle size={22} />

          <h2 className="text-2xl font-bold">
            Alertes
          </h2>

        </div>

        {data.home?.alerts?.length ? (

          data.home.alerts.map(
            (
              alert: any,
              index: number,
            ) => (

              <div
                key={index}
                className="border-l-4 border-red-500 bg-red-50 p-4 rounded-xl mb-4"
              >

                <div className="font-semibold">
                  {alert.title}
                </div>

                <div className="text-sm text-zinc-600">
                  {alert.message}
                </div>

              </div>

            )
          )

        ) : (

          <div className="text-zinc-500">
            Aucune alerte active.
          </div>

        )}

      </div>

    </div>

  );

}

function MetricCard({
  title,
  value,
}: any) {

  return (

    <div className="bg-white rounded-3xl p-6 shadow-sm hover:shadow-lg transition">

      <div className="text-zinc-500 text-sm">
        {title}
      </div>

      <div className="text-4xl font-black mt-2">
        {value}
      </div>

    </div>

  );

}

function InfoCard({
  title,
  icon,
  children,
}: any) {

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