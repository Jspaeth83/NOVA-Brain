import type { NavigationView } from "./types/navigation";
import type { WorkspaceStatus } from "./types/workspace";
import { useEffect, useState, useSyncExternalStore } from "react";
import { getWorkspace } from "./services/workspaceService";
import { getLoadingSnapshot, subscribeLoading } from "./services/loadingTracker";
import Rail from "./shell/Rail";
import LoadingIndicator from "./shell/LoadingIndicator";
import CommandBar from "./shell/CommandBar";
import DocumentBrowser from "./shell/DocumentBrowser";
import DocumentTree from "./shell/DocumentTree";
import ConnectedProfiles from "./shell/ConnectedProfiles";
import CommunicationBriefing from "./shell/CommunicationBriefing";
import MailExportUpload from "./shell/MailExportUpload";
import DashboardView from "./views/DashboardView";
import OffersView from "./views/OffersView";
import AccountsView from "./views/AccountsView";
import ActionsView from "./views/ActionsView";
import AnalysisView from "./views/AnalysisView";
import WatchView from "./views/WatchView";
import SettingsView from "./views/SettingsView";
import OrdersView from "./views/OrdersView";
import IntegratedImportView from "./views/IntegratedImportView";
import SuppliersView from "./views/SuppliersView";
import TariffsView from "./views/TariffsView";
import LinkedDocuments from "./documents/LinkedDocuments";

const CENTER_VIEWS: Array<{ key: NavigationView; label: string }> = [
  { key: "dashboard", label: "Synthèse" },
  { key: "analysis", label: "Analyses" },
  { key: "actions", label: "Actions" },
];
const cloudApi = (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/$/, '');
const isDesktop = typeof window !== 'undefined' && '__TAURI_INTERNALS__' in window;

function App() {
  const [view, setView] = useState<NavigationView>(() => new URLSearchParams(window.location.search).get('view') === 'imports' ? 'imports' : 'dashboard');
  const [reloadKey, setReloadKey] = useState(0);
  const [storage, setStorage] = useState<WorkspaceStatus | null>(null);
  const [cloudOnline, setCloudOnline] = useState(false);
  const [workspacePending, setWorkspacePending] = useState(isDesktop);
  const loading = useSyncExternalStore(subscribeLoading, getLoadingSnapshot);
  useEffect(() => {
    let active = true;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 30000);
    if (cloudApi) {
      fetch(`${cloudApi}/health`, { signal: controller.signal })
        .then(response => { if (active) setCloudOnline(response.ok); })
        .catch(() => { if (active) setCloudOnline(false); });
    }
    if (isDesktop) {
      getWorkspace().then(value => { if (active) setStorage(value); })
        .catch(() => { if (active) setStorage(null); })
        .finally(() => { if (active) setWorkspacePending(false); });
    } else {
      setStorage(null);
      setWorkspacePending(false);
    }
    return () => { active = false; clearTimeout(timeout); controller.abort(); };
  }, [reloadKey]);
  function reloadViews() { setWorkspacePending(isDesktop); setReloadKey(value => value + 1); }
  const isCenter = CENTER_VIEWS.some(item => item.key === view);
  return (
    <div className="nova-root">
      <main className="nova-stage">
        <CommandBar view={view} storage={storage} onRefresh={reloadViews} />
        {isCenter && <nav aria-label="Sections du centre de décision" style={{ display: "flex", flexWrap: "wrap", gap: 8, padding: "12px 20px" }}>
          {CENTER_VIEWS.map(({ key, label }) => <button key={key} type="button" onClick={() => setView(key)} aria-current={view === key ? "page" : undefined} className={view === key ? "nova-primary" : "nova-ghost"}>{label}</button>)}
        </nav>}
        <div className="nova-panel" key={`${view}-${reloadKey}`}>
          {view === "dashboard" && <DashboardView onRefresh={reloadViews} />}
          {view === "orders" && <OrdersView />}
          {view === "quotes" && <OffersView />}
          {view === "tariffs" && <TariffsView />}
          {view === "actions" && <ActionsView />}
          {view === "watch" && <WatchView />}
          {view === "analysis" && <AnalysisView />}
          {view === "imports" && <IntegratedImportView onImported={reloadViews} />}
          {view === "suppliers" && <SuppliersView />}
          {view === "accounts" && <><CommunicationBriefing key={reloadKey} /><ConnectedProfiles /><MailExportUpload onImported={reloadViews} /><AccountsView /></>}
          {view === "settings" && <SettingsView />}
          {view === "tariffs" && <LinkedDocuments tab="tarifs" />}
          {view === "suppliers" && <LinkedDocuments tab="fournisseurs" />}
          {view === "orders" && <LinkedDocuments tab="commandes" />}
          {isCenter && <LinkedDocuments tab="centre-de-decision" />}
          <details style={{ marginTop: 24, padding: 16, border: "1px solid #94a3b855", borderRadius: 12 }}><summary style={{ cursor: "pointer", fontWeight: 600 }}>Explorer les dossiers et sous-dossiers</summary><DocumentTree /></details>
          <details style={{ marginTop: 16, padding: 16, border: "1px solid #94a3b855", borderRadius: 12 }}><summary style={{ cursor: "pointer", fontWeight: 600 }}>Consulter et analyser un PDF</summary><DocumentBrowser key={reloadKey} /></details>
        </div>
      </main>
      <LoadingIndicator />
      <Rail view={view} onSelect={setView} busy={workspacePending || loading.count > 0} connected={storage !== null} cloudOnline={cloudOnline} message={loading.message || (workspacePending ? "Connexion aux données" : undefined)} />
    </div>
  );
}
export default App;
