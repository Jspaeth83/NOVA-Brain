import type { NavigationView } from "../types/navigation";
import type { WorkspaceStatus } from "../types/workspace";

import { useEffect, useState } from "react";

import TranslateBadge from "./TranslateBadge";

/*
 * Titres et sous-titres de la barre de commande.
 *
 * DEUX Record SUR LE TYPE NavigationView, ET C'EST VOULU :
 * ajouter une vue au rail sans lui donner de titre ne compile
 * pas. C'est un garde-fou : il empeche une vue d'exister a
 * moitie.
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

/*
 * LE BANDEAU DE MIGRATION EST TEMPORAIRE, ET IL DOIT DISPARAITRE.
 *
 * Il annoncait "Migration deja effectuee le ..." a chaque
 * demarrage : une fois la migration faite, cette phrase n'apprend
 * plus rien et encombre la barre. Il ne s'affiche donc que pendant
 * quelques secondes, et seulement s'il annonce autre chose qu'une
 * migration deja terminee.
 */

const MIGRATION_VISIBLE_MS = 6000;

function migrationNotice(message: string): string {
  if (!message) {
    return "";
  }

  const low = message.toLowerCase();

  if (
    low.includes("deja effectuee") ||
    low.includes("déjà effectuée")
  ) {
    return "";
  }

  if (low.includes("aucune migration necessaire")) {
    return "";
  }

  return message;
}

function CommandBar({
  view,
  storage,
  onRefresh,
}: {
  view: NavigationView;
  storage: WorkspaceStatus | null;
  onRefresh: () => void;
}) {
  const migration = migrationNotice(
    storage?.storage?.migration ?? "",
  );

  const [showMigration, setShowMigration] = useState(false);

  useEffect(() => {
    if (!migration) {
      setShowMigration(false);

      return;
    }

    setShowMigration(true);

    const timer = window.setTimeout(() => {
      setShowMigration(false);
    }, MIGRATION_VISIBLE_MS);

    return () => {
      window.clearTimeout(timer);
    };
  }, [migration]);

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

        {showMigration && migration && (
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
