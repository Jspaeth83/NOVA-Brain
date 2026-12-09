import type { NavigationView } from "../types/navigation";
import type { WorkspaceStatus } from "../types/workspace";

import TranslateBadge from "./TranslateBadge";

/*
 * Titres et sous-titres de la barre de commande.
 *
 * DEUX Record SUR LE TYPE NavigationView, ET C'EST VOULU :
 *
 * ajouter une vue au rail sans lui donner de titre ne compile
 * pas. C'est un garde-fou, pas une gene : il empeche une vue
 * d'exister a moitie, et c'est exactement ce qui casse un build
 * quand on branche un nouvel onglet.
 */

const TITLES: Record<NavigationView, string> = {
  dashboard: "Centre de decision",
  orders: "Commandes",
  tarifs: "Tarifs",
  watch: "Veille",
  sectors: "Marches",
  suppliers: "Fournisseurs",
  imports: "Import",
  accounts: "Comptes",
};

const SUBTITLES: Record<NavigationView, string> = {
  dashboard: "Ce qu'il faut faire cette semaine",
  orders: "Bons de commande et factures pro forma",
  tarifs: "Les catalogues de vos fournisseurs",
  watch: "Ce qui bouge sur vos marches",
  sectors: "Les rayons que vous suivez",
  suppliers: "Qui vous approvisionne",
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
