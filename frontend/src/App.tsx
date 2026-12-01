import { useEffect, useState } from "react";

import type { BrainAnalysis } from "./types/brain";
import type { Offer } from "./types/offer";
import type { NavigationView } from "./types/navigation";

import { getBrainAnalysis } from "./services/novaApi";
import { getOffers } from "./services/offersService";

import DashboardView from "./views/DashboardView";
import OffersView from "./views/OffersView";
import ImportView from "./views/ImportView";
import SuppliersView from "./views/SuppliersView";

function App() {
  const [view, setView] =
    useState<NavigationView>(
      "dashboard"
    );

  const [data, setData] =
    useState<BrainAnalysis | null>(
      null
    );

  const [offers, setOffers] =
    useState<Offer[]>([]);

  const [loading, setLoading] =
    useState(true);

  useEffect(() => {
    async function load() {
      try {
        const loadedOffers =
          await getOffers();

        setOffers(
          loadedOffers
        );

        try {
          const result =
            await getBrainAnalysis();

          setData(
            result
          );
        } catch {
          console.log(
            "Backend indisponible"
          );
        }
      } finally {
        setLoading(false);
      }
    }

    load();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen bg-zinc-950 flex items-center justify-center">
        <div className="text-center">
          <div className="text-5xl font-black text-white mb-4">
            NOVA Brain
          </div>

          <div className="text-blue-400">
            Chargement...
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-zinc-950 flex">

      <aside className="w-72 bg-gradient-to-b from-black via-zinc-950 to-slate-950 text-white border-r border-zinc-800 p-6">

        <div className="mb-12">

          <h1 className="text-4xl font-black tracking-tight">
            NOVA
          </h1>

          <div className="text-xl text-zinc-300 font-semibold">
            Brain
          </div>

          <div className="h-px bg-zinc-800 my-6" />

          <div className="text-xs uppercase tracking-[0.3em] text-blue-400">
            Système opérationnel
          </div>

        </div>

        <nav className="space-y-3">

          <SidebarItem
            icon="🏠"
            label="Centre de Décision"
            active={
              view ===
              "dashboard"
            }
            onClick={() =>
              setView(
                "dashboard"
              )
            }
          />

          <SidebarItem
            icon="🚚"
            label="Offres"
            active={
              view ===
              "offers"
            }
            onClick={() =>
              setView(
                "offers"
              )
            }
          />

          <SidebarItem
            icon="📁"
            label="Import"
            active={
              view ===
              "imports"
            }
            onClick={() =>
              setView(
                "imports"
              )
            }
          />

          <SidebarItem
            icon="🏭"
            label="Fournisseurs"
            active={
              view ===
              "suppliers"
            }
            onClick={() =>
              setView(
                "suppliers"
              )
            }
          />

        </nav>

        <div className="mt-auto pt-10">

          <div className="rounded-2xl bg-zinc-900 border border-zinc-800 p-4">

            <div className="text-xs uppercase text-zinc-500 mb-2">
              État
            </div>

            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-emerald-500" />

              <span className="text-sm text-zinc-300">
                En ligne
              </span>
            </div>

          </div>

        </div>

      </aside>

      <main className="flex-1 overflow-y-auto bg-gradient-to-br from-zinc-100 via-slate-100 to-zinc-200 p-8">

        {view ===
          "dashboard" &&
          data && (
            <DashboardView
              data={data}
            />
          )}

        {view ===
          "dashboard" &&
          !data && (
            <div className="max-w-7xl mx-auto">

              <div className="bg-white rounded-3xl p-10 shadow-lg">

                <h1 className="text-4xl font-black mb-4">
                  NOVA Brain
                </h1>

                <div className="text-red-500 font-medium">
                  Impossible de joindre le backend
                </div>

              </div>

            </div>
          )}

        {view === "offers" && (
          <OffersView
            offers={offers}
          />
        )}

        {view === "imports" && (
          <ImportView />
        )}

        {view === "suppliers" && (
          <SuppliersView />
        )}

      </main>

    </div>
  );
}

function SidebarItem({
  icon,
  label,
  active,
  onClick,
}: {
  icon: string;
  label: string;
  active?: boolean;
  onClick?: () => void;
}) {
  return (
    <button
      onClick={onClick}
      className={`w-full flex items-center gap-4 px-5 py-4 rounded-2xl text-left transition-all duration-200 ${
        active
          ? "bg-gradient-to-r from-blue-600 to-blue-500 text-white shadow-lg"
          : "text-zinc-300 hover:bg-zinc-900 hover:text-white"
      }`}
    >
      <span className="text-xl">
        {icon}
      </span>

      <span className="font-medium">
        {label}
      </span>
    </button>
  );
}

export default App;