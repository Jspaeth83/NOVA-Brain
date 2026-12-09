import type { NavigationView } from "./types/navigation";
import type { WorkspaceStatus } from "./types/workspace";

import { useEffect, useState } from "react";

import { getWorkspace } from "./services/workspaceService";

import Core from "./shell/Core";
import Rail from "./shell/Rail";
import CommandBar from "./shell/CommandBar";

import DashboardView from "./views/DashboardView";
import AccountsView from "./views/AccountsView";
import WatchView from "./views/WatchView";
import SectorsView from "./views/SectorsView";
import OrdersView from "./views/OrdersView";
import ImportView from "./views/ImportView";
import SuppliersView from "./views/SuppliersView";
import TarifsView from "./views/TarifsView";

/*
 * Coquille de l'application.
 *
 * QUATRE VUES ONT DISPARU AU FIL DU NETTOYAGE : Briefing et
 * Savoir, fondus dans le Centre ; Actions, dont le plan y est
 * passe ; Analyse, dont les chiffres y sont et dont le recalcul
 * est devenu un bouton ; Offres, qui reprenait les tarifs.
 *
 * Ce qui reste ouvre un geste que le Centre ne porte pas.
 */

function App() {
  const [view, setView] =
    useState<NavigationView>("dashboard");

  const [reloadKey, setReloadKey] = useState(0);

  const [storage, setStorage] =
    useState<WorkspaceStatus | null>(null);

  useEffect(() => {
    let active = true;

    getWorkspace()
      .then((value) => {
        if (active) {
          setStorage(value);
        }
      })
      .catch(() => {
        if (active) {
          setStorage(null);
        }
      });

    return () => {
      active = false;
    };
  }, [reloadKey]);

  function reloadViews() {
    setReloadKey((value) => value + 1);
  }

  const documentCount =
    storage?.storage?.documents_count ?? 0;

  return (
    <div className="nova-root">
      <Core
        view={view}
        documents={documentCount}
        ready={Boolean(storage)}
      />

      <main className="nova-stage">
        <CommandBar
          view={view}
          storage={storage}
          onRefresh={reloadViews}
        />

        <div className="nova-panel" key={reloadKey}>
          {view === "dashboard" && (
            <DashboardView onRefresh={reloadViews} />
          )}

          {view === "orders" && <OrdersView />}

          {view === "tarifs" && <TarifsView />}

          {view === "watch" && <WatchView />}

          {view === "sectors" && <SectorsView />}

          {view === "imports" && (
            <ImportView onImported={reloadViews} />
          )}

          {view === "suppliers" && <SuppliersView />}

          {view === "accounts" && <AccountsView />}
        </div>
      </main>

      <Rail view={view} onSelect={setView} />
    </div>
  );
}

export default App;
