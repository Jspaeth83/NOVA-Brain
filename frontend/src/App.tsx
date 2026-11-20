import { useEffect, useState } from "react";
import {
  BarChart3,
  Flame,
  AlertTriangle,
  TrendingUp,
  Users,
  Calendar,
  CloudSun,
  ShieldAlert,
} from "lucide-react";

import { getBrainAnalysis } from "./services/novaApi";
import type { BrainAnalysis } from "./types/brain";

function App() {
  const [data, setData] =
    useState<BrainAnalysis | null>(null);

  const [loading, setLoading] =
    useState(true);

  useEffect(() => {
    async function load() {
      try {
        const result =
          await getBrainAnalysis();

        setData(result);
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    }

    load();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-zinc-100">
        <div className="text-2xl font-semibold">
          Chargement NOVA Brain...
        </div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-zinc-100">
        <div className="text-red-500 text-xl">
          Impossible de joindre NOVA Brain
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-zinc-100 flex">
      <aside className="w-72 bg-zinc-950 text-white p-6">
        <h1 className="text-3xl font-bold">
          NOVA Brain
        </h1>

        <p className="text-zinc-400 text-sm mt-2 mb-10">
          Chef des ventes IA
        </p>

        <nav className="space-y-3">
          <SidebarItem
            label="Centre de Décision"
            icon="🏠"
            active
          />

          <SidebarItem
            label="Actions"
            icon="🎯"
          />

          <SidebarItem
            label="Clients"
            icon="👥"
          />

          <SidebarItem
            label="Fournisseurs"
            icon="🚚"
          />

          <SidebarItem
            label="Territoire"
            icon="🗺"
          />

          <SidebarItem
            label="Intelligence"
            icon="🧠"
          />

          <SidebarItem
            label="Paramètres"
            icon="⚙"
          />
        </nav>
      </aside>

      <main className="flex-1 p-8 overflow-y-auto">
        <div className="max-w-7xl mx-auto">

          <div className="mb-8">
            <h1 className="text-4xl font-bold">
              Centre de Décision
            </h1>

            <p className="text-zinc-500 mt-2">
              Analyse temps réel NOVA Brain
            </p>
          </div>

          <div className="grid grid-cols-4 gap-5 mb-8">
            <StatCard
              title="Clients"
              value={String(
                data.resume_executif.clients
              )}
            />

            <StatCard
              title="Fournisseurs"
              value={String(
                data.resume_executif.suppliers
              )}
            />

            <StatCard
              title="CA"
              value={`${Math.round(
                data.resume_executif.revenue
              ).toLocaleString()} €`}
            />

            <StatCard
              title="Commissions"
              value={`${Math.round(
                data.resume_executif.commission
              ).toLocaleString()} €`}
            />
          </div>

          <div className="bg-white rounded-3xl p-8 shadow-sm border-l-8 border-amber-500 mb-8">
            <div className="flex items-center gap-3 mb-4">
              <Flame className="text-amber-500" />

              <h2 className="text-3xl font-bold">
                Priorité n°1
              </h2>
            </div>

            <h3 className="text-2xl font-semibold">
              {data.priorite_1?.client}
            </h3>

            <p className="text-zinc-600 mt-2">
              {data.priorite_1?.reason}
            </p>

            <p className="text-zinc-600 mt-2">
              Impact estimé :
              {" "}
              {data.priorite_1?.impact}
              €
            </p>
          </div>

          <div className="grid grid-cols-2 gap-6 mb-6">

            <Card
              title="Actions de la semaine"
              icon={<BarChart3 />}
            >
              {data.actions_semaine?.map(
                (
                  action,
                  index
                ) => (
                  <div
                    key={index}
                    className="border-b border-zinc-200 py-4"
                  >
                    <div className="font-semibold">
                      {action.client}
                    </div>

                    <div className="text-zinc-500">
                      {action.title}
                    </div>

                    <div className="text-zinc-500">
                      {action.reason}
                    </div>

                    <div className="font-semibold mt-1">
                      Impact : {action.impact}€
                    </div>
                  </div>
                )
              )}
            </Card>

            <Card
              title="Signaux Marché"
              icon={<TrendingUp />}
            >
              {data.market_signals?.map(
                (
                  signal,
                  index
                ) => (
                  <div
                    key={index}
                    className="border-b border-zinc-200 py-4"
                  >
                    <div className="font-semibold">
                      {signal.title}
                    </div>

                    <div className="text-zinc-500">
                      Impact :
                      {" "}
                      {signal.impact}
                    </div>
                  </div>
                )
              )}
            </Card>

          </div>

          <div className="grid grid-cols-2 gap-6 mb-6">

            <Card
              title="Saisonnalité"
              icon={<Calendar />}
            >
              {data.seasonality_signals?.map(
                (
                  signal,
                  index
                ) => (
                  <div
                    key={index}
                    className="border-b border-zinc-200 py-4"
                  >
                    <div className="font-semibold">
                      {signal.title}
                    </div>

                    <div className="text-zinc-500">
                      Période :
                      {" "}
                      {signal.period}
                    </div>

                    <div className="text-zinc-500">
                      Importance :
                      {" "}
                      {signal.importance}
                    </div>
                  </div>
                )
              )}
            </Card>

            <Card
              title="Opportunités Marché"
              icon={<TrendingUp />}
            >
              {data.market_opportunities?.map(
                (
                  opportunity,
                  index
                ) => (
                  <div
                    key={index}
                    className="border-b border-zinc-200 py-4"
                  >
                    <div className="font-semibold">
                      {opportunity.title}
                    </div>

                    <div className="text-zinc-500">
                      {opportunity.reason}
                    </div>
                  </div>
                )
              )}
            </Card>

          </div>

          <div className="grid grid-cols-2 gap-6 mb-6">

            <Card
              title="Intelligence Météo"
              icon={<CloudSun />}
            >
              {data.weather_signals?.map(
                (
                  signal,
                  index
                ) => (
                  <div
                    key={index}
                    className="border-b border-zinc-200 py-4"
                  >
                    <div className="font-semibold">
                      {signal.title}
                    </div>

                    <div className="text-zinc-500">
                      Impact :
                      {" "}
                      {signal.impact}
                    </div>

                    <div className="text-zinc-500">
                      Importance :
                      {" "}
                      {signal.importance}
                    </div>
                  </div>
                )
              )}
            </Card>

            <Card
              title="Veille Concurrentielle"
              icon={<ShieldAlert />}
            >
              {data.competitive_signals?.map(
                (
                  signal,
                  index
                ) => (
                  <div
                    key={index}
                    className="border-b border-zinc-200 py-4"
                  >
                    <div className="font-semibold">
                      {signal.title}
                    </div>

                    <div className="text-zinc-500">
                      Impact :
                      {" "}
                      {signal.impact}
                    </div>

                    <div className="text-zinc-500">
                      Importance :
                      {" "}
                      {signal.importance}
                    </div>
                  </div>
                )
              )}
            </Card>

          </div>

          <div className="grid grid-cols-2 gap-6">

            <Card
              title="Clients à risque"
              icon={<AlertTriangle />}
            >
              {data.clients_risque?.map(
                (
                  client: any,
                  index: number
                ) => (
                  <div
                    key={index}
                    className="border-b border-zinc-200 py-4"
                  >
                    <div className="font-semibold">
                      {client.client}
                    </div>

                    <div className="text-zinc-500">
                      {client.days_since}
                      {" "}
                      jours sans commande
                    </div>

                    <div className="text-zinc-500">
                      CA :
                      {" "}
                      {Math.round(
                        client.revenue
                      )}
                      €
                    </div>

                    <div className="text-zinc-500">
                      Score :
                      {" "}
                      {client.score}
                    </div>
                  </div>
                )
              )}
            </Card>

            <Card
              title="Clients à potentiel"
              icon={<Users />}
            >
              {data.clients_potentiel?.map(
                (
                  client: any,
                  index: number
                ) => (
                  <div
                    key={index}
                    className="border-b border-zinc-200 py-4"
                  >
                    <div className="font-semibold">
                      {client.client}
                    </div>

                    <div className="text-zinc-500">
                      Segment :
                      {" "}
                      {client.segment}
                    </div>

                    <div className="text-zinc-500">
                      CA :
                      {" "}
                      {Math.round(
                        client.revenue
                      )}
                      €
                    </div>

                    <div className="text-zinc-500">
                      Score :
                      {" "}
                      {client.score}
                    </div>
                  </div>
                )
              )}
            </Card>

          </div>

        </div>
      </main>
    </div>
  );
}

function Card({
  title,
  icon,
  children,
}: any) {
  return (
    <div className="bg-white rounded-3xl p-6 shadow-sm">
      <div className="flex items-center gap-3 mb-5">
        {icon}

        <h2 className="text-2xl font-bold">
          {title}
        </h2>
      </div>

      {children}
    </div>
  );
}

function StatCard({
  title,
  value,
}: {
  title: string;
  value: string;
}) {
  return (
    <div className="bg-white rounded-3xl p-6 shadow-sm">
      <p className="text-zinc-500 text-sm">
        {title}
      </p>

      <h2 className="text-3xl font-bold mt-2">
        {value}
      </h2>
    </div>
  );
}

function SidebarItem({
  label,
  icon,
  active = false,
}: {
  label: string;
  icon: string;
  active?: boolean;
}) {
  return (
    <div
      className={`flex items-center gap-3 px-4 py-3 rounded-xl ${
        active
          ? "bg-zinc-800"
          : "hover:bg-zinc-900"
      }`}
    >
      <span>{icon}</span>
      <span>{label}</span>
    </div>
  );
}

export default App;