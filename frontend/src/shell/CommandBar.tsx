import type { NavigationView } from "../types/navigation";
import type { WorkspaceStatus } from "../types/workspace";

import TranslateBadge from "./TranslateBadge";

const TITLES: Record<NavigationView, string> = {
  dashboard: "Centre de decision",
  orders: "Commandes",
  actions: "Plan d'action",
  watch: "Veille",
  sectors: "Marches",
  analysis: "Analyse",
  suppliers: "Fournisseurs",
  offers: "Offres",
  knowledge: "Connaissances",
  imports: "Import",
  accounts: "Comptes",
};

const SUBTITLES: Record<NavigationView, string> = {
  dashboard: "Ce qu'il faut faire cette semaine",
  orders: "Bons de commande et factures pro forma",
  actions: "Priorites datees et argumentees",
  watch: "Ce qui bouge sur vos marches",
  sectors: "Les rayons que vous suivez",
  analysis: "Vos chiffres et vos relations",
  suppliers: "Qui vous approvisionne",
  offers: "Ce que vous proposez",
  knowledge: "Ce que NOVA a compris",
  imports: "Deposer vos documents",
  accounts: "Boite mail et agenda",
};

function CommandBar({
  view,
  storage,
  onRefresh,
}: {
  view: NavigationView;
  storage: WorkspaceStatus | null;
  onRefresh: () => void;
}) {
  const migration =
    storage?.storage?.migration ?? "";

  const count =
    storage?.storage?.documents_count ?? 0;

  return (
    <header className="nova-command">
      <div className="nova-command-head">
        <h1 className="nova-command-title">
          {TITLES[view]}
        </h1>

        <p className="nova-command-sub">
          {SUBTITLES[view]}
        </p>
      </div>

      <div className="nova-command-meta">
        <span
          className={
            count > 0 ? "nova-state is-live" : "nova-state"
          }
        >
          <span className="nova-state-dot" />

          {count > 0
            ? `${count} document${count > 1 ? "s" : ""} lu${
                count > 1 ? "s" : ""
              }`
            : "aucun document"}
        </span>

        <TranslateBadge />

        {migration && (
          <span className="nova-command-note">
            {migration}
          </span>
        )}

        <button className="nova-ghost" onClick={onRefresh}>
          Rafraichir
        </button>
      </div>
    </header>
  );
}

export default CommandBar;
