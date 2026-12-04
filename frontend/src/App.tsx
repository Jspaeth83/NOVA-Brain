import { useEffect, useState } from "react";

import type {
  Diagnostic,
  RefreshResult,
} from "./types/diagnostics";
import type { NavigationView } from "./types/navigation";

import {
  getDiagnostic,
  refreshAnalysis,
} from "./services/actionsService";

import DashboardView from "./views/DashboardView";
import BriefingView from "./views/BriefingView";
import AccountsView from "./views/AccountsView";
import ActionsView from "./views/ActionsView";
import AnalysisView from "./views/AnalysisView";
import WatchView from "./views/WatchView";
import KnowledgeView from "./views/KnowledgeView";
import OffersView from "./views/OffersView";
import ImportView from "./views/ImportView";
import SuppliersView from "./views/SuppliersView";

function App() {
  const [view, setView] =
    useState<NavigationView>("dashboard");

  const [reloadKey, setReloadKey] = useState(0);

  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);
  const [diagnostic, setDiagnostic] =
    useState<Diagnostic | null>(null);

  useEffect(() => {
    let active = true;

    getDiagnostic()
      .then((value) => {
        if (active) {
          setDiagnostic(value);
        }
      })
      .catch(() => {
        if (active) {
          setDiagnostic(null);
        }
      });

    return () => {
      active = false;
    };
  }, [reloadKey]);

  function reloadViews() {
    setReloadKey((value) => value + 1);
    setStatus("Affichage recharge.");
  }

  async function reanalyze() {
    setBusy(true);
    setStatus("Analyse des documents en cours...");

    try {
      const result: RefreshResult =
        await refreshAnalysis();

      setStatus(
        `${result.sales} ligne(s) de vente, ` +
          `${result.clients} client(s), ` +
          `${result.suppliers} fournisseur(s), ` +
          `${result.products} produit(s).`,
      );

      setReloadKey((value) => value + 1);
    } catch (cause) {
      setStatus(
        cause instanceof Error
          ? cause.message
          : "Analyse impossible.",
      );
    } finally {
      setBusy(false);
    }
  }

  const documentCount = diagnostic?.documents ?? 0;

  return (
    <div className="min-h-screen bg-zinc-950 flex">
      <aside className="w-72 bg-gradient-to-b from-black via-zinc-950 to-slate-950 text-white border-r border-zinc-800 p-6 flex flex-col">
        <div className="mb-10">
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
            label="Briefing"
            active={view === "briefing"}
            onClick={() => setView("briefing")}
          />

          <SidebarItem
            label="Centre de Decision"
            active={view === "dashboard"}
            onClick={() => setView("dashboard")}
          />

          <SidebarItem
            label="Plan d'action"
            active={view === "actions"}
            onClick={() => setView("actions")}
          />

          <SidebarItem
            label="Veille"
            active={view === "watch"}
            onClick={() => setView("watch")}
          />

          <SidebarItem
            label="Analyse"
            active={view === "analysis"}
            onClick={() => setView("analysis")}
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

          <SidebarItem
            label="Comptes"
            active={view === "accounts"}
            onClick={() => setView("accounts")}
          />
        </nav>

        <div className="mt-auto pt-8 space-y-3">
          <div className="text-xs text-zinc-500">
            {diagnostic
              ? `${documentCount} document(s) dans le vault`
              : "Vault non lu"}
          </div>

          <button
            onClick={reanalyze}
            disabled={busy}
            className="w-full px-5 py-4 rounded-2xl bg-blue-600 text-white hover:bg-blue-700 transition disabled:opacity-50"
          >
            {busy
              ? "Analyse en cours..."
              : "Relancer l'analyse"}
          </button>

          <button
            onClick={reloadViews}
            className="w-full px-5 py-4 rounded-2xl bg-zinc-900 text-zinc-300 hover:bg-zinc-800 hover:text-white transition"
          >
            Rafraichir l'affichage
          </button>

          {status && (
            <div className="text-xs text-zinc-400 leading-relaxed">
              {status}
            </div>
          )}
        </div>
      </aside>

      <main className="flex-1 overflow-y-auto bg-gradient-to-br from-zinc-100 via-slate-100 to-zinc-200 p-8">
        {view === "briefing" && (
          <BriefingView key={reloadKey} />
        )}

        {view === "dashboard" && (
          <DashboardView onRefresh={reloadViews} />
        )}

        {view === "actions" && (
          <ActionsView key={reloadKey} />
        )}

        {view === "watch" && (
          <WatchView key={reloadKey} />
        )}

        {view === "analysis" && (
          <AnalysisView key={reloadKey} />
        )}

        {view === "knowledge" && (
          <KnowledgeView key={reloadKey} />
        )}

        {view === "offers" && (
          <OffersView key={reloadKey} />
        )}

        {view === "imports" && (
          <ImportView
            key={reloadKey}
            onImported={reloadViews}
          />
        )}

        {view === "suppliers" && (
          <SuppliersView key={reloadKey} />
        )}

        {view === "accounts" && (
          <AccountsView key={reloadKey} />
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
      <span className="font-medium">{label}</span>
    </button>
  );
}

export default App;
