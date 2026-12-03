import { useEffect, useState } from "react";

import type { NavigationView } from "./types/navigation";

import DashboardView from "./views/DashboardView";
import KnowledgeView from "./views/KnowledgeView";
import OffersView from "./views/OffersView";
import ImportView from "./views/ImportView";
import SuppliersView from "./views/SuppliersView";

function App() {

  const [view, setView] =
    useState<NavigationView>("dashboard");

  const [reloadKey, setReloadKey] =
    useState(0);

  function refresh() {
    setReloadKey((value) => value + 1);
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

        </div>

        <nav className="space-y-2">

          <SidebarItem
            label="Centre de Decision"
            active={view === "dashboard"}
            onClick={() => setView("dashboard")}
          />

          <SidebarItem
            label="Connaissances"
            active={view === "knowledge"}
            onClick={() => setView("knowledge")}
          />

          <SidebarItem
            label="Offres"
            active={view === "offers"}
            onClick={() => setView("offers")}
          />

          <SidebarItem
            label="Import"
            active={view === "imports"}
            onClick={() => setView("imports")}
          />

          <SidebarItem
            label="Fournisseurs"
            active={view === "suppliers"}
            onClick={() => setView("suppliers")}
          />

        </nav>

        <button
          onClick={refresh}
          className="mt-10 w-full px-5 py-4 rounded-2xl bg-zinc-900 text-zinc-300 hover:bg-zinc-800 hover:text-white transition"
        >
          Recharger les donnees
        </button>

      </aside>

      <main className="flex-1 overflow-y-auto bg-gradient-to-br from-zinc-100 via-slate-100 to-zinc-200 p-8">

        {view === "dashboard" && (
          <DashboardView onRefresh={refresh} />
        )}

        {view === "knowledge" && (
          <KnowledgeView key={reloadKey} />
        )}

        {view === "offers" && (
          <OffersView key={reloadKey} />
        )}

        {view === "imports" && (
          <ImportView key={reloadKey} onImported={refresh} />
        )}

        {view === "suppliers" && (
          <SuppliersView key={reloadKey} />
        )}

      </main>

    </div>

  );

}

function SidebarItem({
  label,
  active,
  onClick,
}: {
  label: string;
  active?: boolean;
  onClick?: () => void;
}) {

  return (

    <button
      onClick={onClick}
      className={`w-full px-5 py-4 rounded-2xl text-left transition-all duration-200 ${
        active
          ? "bg-gradient-to-r from-blue-600 to-blue-500 text-white shadow-lg"
          : "text-zinc-300 hover:bg-zinc-900 hover:text-white"
      }`}
    >

      <span className="font-medium">
        {label}
      </span>

    </button>

  );

}

export default App;
