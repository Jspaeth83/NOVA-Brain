import { useEffect, useState } from "react";
import { BarChart3, Flame, AlertTriangle, TrendingUp, Users } from "lucide-react";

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
      {/* SIDEBAR */}

      <aside className="w-72 bg-zinc-950 text-white flex flex-col p-6">
        <div className="mb-10">
          <h1 className="text-3xl font-bold">
            NOVA Brain
          </h1>

          <p className="text-zinc-400 text-sm mt-2">
            Chef des ventes IA
          </p>
        </div>

        <nav className="space-y-3">

          <SidebarItem
            active
            icon="🏠"
            label="Centre de Décision"
          />

          <SidebarItem
            icon="🎯"
            label="Actions"
          />

          <SidebarItem
            icon="👥"
            label="Clients"
          />

          <SidebarItem
            icon="🚚"
            label="Fournisseurs"
          />

          <SidebarItem
            icon="🗺"
            label="Territoire"
          />

          <SidebarItem
            icon="🧠"
            label="Intelligence"
          />

          <SidebarItem
            icon="⚙"
            label="Paramètres"
          />
        </nav>
      </aside>

      {/* MAIN */}

      <main className="flex-1 p-8 overflow-y-auto">
        <div className="max-w-7xl mx-auto">

          <div className="mb-8">
            <h1 className="text-4xl font-bold text-zinc-900">
              Centre de Décision
            </h1>

            <p className="text-zinc-500 mt-2">
              Analyse temps réel NOVA Brain
            </p>
          </div>

          {/* KPI */}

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

          {/* PRIORITE 1 */}

          <div className="bg-white rounded-3xl p-8 shadow-sm border-l-8 border-amber-500 mb-8">

            <div className="flex items-center gap-3 mb-4">
              <Flame
                className="text-amber-500"
              />
              <h2 className="text-3xl font-bold">
                Priorité n°1
              </h2>
            </div>

            <h3 className="text-2xl font-semibold mb-2">
              {
                data.priorite_1
                  ?.client
              }
            </h3>

            <p className="text-zinc-600">
              {
                data.priorite_1
                  ?.reason
              }
            </p>

            <p className="text-zinc-600 mt-2">
              Impact estimé :{" "}
              {
                data.priorite_1
                  ?.impact
              }
              €
            </p>
          </div>

          <div className="grid grid-cols-2 gap-6">

            {/* ACTIONS */}

            <div className="bg-white rounded-3xl p-6 shadow-sm">

              <div className="flex items-center gap-3 mb-5">
                <BarChart3 />
                <h2 className="text-2xl font-bold">
                  Actions de la semaine
                </h2>
              </div>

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
                      {
                        action.client
                      }
                    </div>

                    <div className="text-zinc-500">
                      {
                        action.title
                      }
                    </div>

                    <div className="text-zinc-500">
                      {
                        action.reason
                      }
                    </div>

                    <div className="text-zinc-900 font-semibold mt-1">
                      Impact :{" "}
                      {
                        action.impact
                      }
                      €
                    </div>
                  </div>
                )
              )}
            </div>

            {/* MARKET */}

            <div className="bg-white rounded-3xl p-6 shadow-sm">

              <div className="flex items-center gap-3 mb-5">
                <TrendingUp />
                <h2 className="text-2xl font-bold">
                  Signaux Marché
                </h2>
              </div>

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
                      {
                        signal.title
                      }
                    </div>

                    <div className="text-zinc-500">
                      Impact :{" "}
                      {
                        signal.impact
                      }
                    </div>
                  </div>
                )
              )}
            </div>

          </div>

          {/* BAS */}

          <div className="grid grid-cols-2 gap-6 mt-6">

            <div className="bg-white rounded-3xl p-6 shadow-sm">

              <div className="flex items-center gap-3 mb-5">
                <AlertTriangle />
                <h2 className="text-2xl font-bold">
                  Clients à risque
                </h2>
              </div>

              {data.clients_risque?.map(
                (
                  client: any,
                  index: number
                ) => (
                  <div
                    key={index}
                    className="py-2"
                  >
                    {
                      client.client
                    }
                  </div>
                )
              )}
            </div>

            <div className="bg-white rounded-3xl p-6 shadow-sm">

              <div className="flex items-center gap-3 mb-5">
                <Users />
                <h2 className="text-2xl font-bold">
                  Clients à potentiel
                </h2>
              </div>

              {data.clients_potentiel?.map(
                (
                  client: any,
                  index: number
                ) => (
                  <div
                    key={index}
                    className="py-2"
                  >
                    {
                      client.client
                    }
                  </div>
                )
              )}
            </div>

          </div>

        </div>
      </main>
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
  icon,
  label,
  active = false,
}: {
  icon: string;
  label: string;
  active?: boolean;
}) {
  return (
    <div
      className={`flex items-center gap-3 px-4 py-3 rounded-xl cursor-pointer transition ${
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