import {
  Rocket,
  CheckCircle2,
  Target,
  TrendingUp,
  Lightbulb,
  Database,
  Building2,
  Package,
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
      <div className="max-w-7xl mx-auto space-y-8">
        <div className="bg-gradient-to-br from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-12 shadow-2xl border border-zinc-800">
          <div className="flex items-center gap-6 mb-8">
            <div className="bg-blue-500/20 p-5 rounded-3xl border border-blue-500/30">
              <Rocket size={42} />
            </div>

            <div>
              <h1 className="text-6xl font-black tracking-tight">
                NOVA Brain
              </h1>

              <p className="text-blue-300 mt-3 text-lg">
                Système opérationnel
              </p>
            </div>
          </div>

          <div className="mt-10">
            <h2 className="text-4xl font-bold mb-4">
              {startup.title}
            </h2>

            <p className="text-xl text-zinc-300 mb-4">
              {startup.message}
            </p>

            <p className="text-zinc-400">
              {startup.assistant_message}
            </p>
          </div>
        </div>

        <div className="grid lg:grid-cols-4 gap-5">
          <StartupCard
            title="Clients"
            value="0"
            icon={<Database />}
          />

          <StartupCard
            title="Fournisseurs"
            value="0"
            icon={<Building2 />}
          />

          <StartupCard
            title="Produits"
            value="0"
            icon={<Package />}
          />

          <StartupCard
            title="Opportunités"
            value="0"
            icon={<Target />}
          />
        </div>

        <div className="bg-zinc-900 text-white rounded-3xl p-10 border border-zinc-800">
          <h2 className="text-3xl font-bold mb-8">
            Initialisation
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
                    size={28}
                  />

                  <div>
                    <div className="font-semibold text-xl">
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

        <div className="bg-white rounded-3xl p-10 shadow-lg">
          <h2 className="text-3xl font-bold mb-8">
            Capacités NOVA
          </h2>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
            <FeatureCard label="PDF" />
            <FeatureCard label="Excel" />
            <FeatureCard label="Word" />
            <FeatureCard label="Catalogues" />
            <FeatureCard label="Factures" />
            <FeatureCard label="Tarifs" />
            <FeatureCard label="Contrats" />
            <FeatureCard label="Commandes" />
            <FeatureCard label="Documents fournisseurs" />
          </div>
        </div>
      </div>
    );
  }

  const summary = data.resume_executif;

  return (
    <div className="max-w-7xl mx-auto space-y-6">

      <div className="bg-gradient-to-r from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-10 shadow-2xl">
        <h1 className="text-5xl font-black">
          NOVA Brain
        </h1>

        <p className="text-blue-300 mt-3 text-lg">
          Analyse opérationnelle disponible
        </p>
      </div>

      <div className="grid md:grid-cols-2 xl:grid-cols-4 gap-5">

        <MetricCard
          title="Clients"
          value={summary?.clients ?? 0}
          color="blue"
        />

        <MetricCard
          title="Fournisseurs"
          value={summary?.suppliers ?? 0}
          color="emerald"
        />

        <MetricCard
          title="Opportunités"
          value={summary?.opportunities ?? 0}
          color="violet"
        />

        <MetricCard
          title="Produits"
          value={
            data.home?.summary?.metrics?.products ??
            0
          }
          color="amber"
        />

      </div>

      <div className="grid md:grid-cols-2 gap-5">

        <MetricCard
          title="CA"
          value={`${summary?.revenue ?? 0} €`}
          color="green"
        />

        <MetricCard
          title="Commissions"
          value={`${summary?.commission ?? 0} €`}
          color="red"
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
              .map((item, index) => (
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
              ))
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
              (signal, index) => (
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
              index: number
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

function StartupCard({
  title,
  value,
  icon,
}: any) {
  return (
    <div className="bg-zinc-900 text-white rounded-3xl p-6 border border-zinc-800">
      <div className="flex justify-between items-center mb-4">
        {icon}

        <span className="text-3xl font-bold">
          {value}
        </span>
      </div>

      <div className="text-zinc-400">
        {title}
      </div>
    </div>
  );
}

function FeatureCard({
  label,
}: {
  label: string;
}) {
  return (
    <div className="bg-zinc-100 rounded-2xl p-4 font-medium">
      {label}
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