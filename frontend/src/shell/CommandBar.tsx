import type { NavigationView } from "../types/navigation";
import type { WorkspaceStatus } from "../types/workspace";
import TranslateBadge from "./TranslateBadge";

const TITLES: Record<NavigationView, string> = {
  dashboard: "Centre de décision", orders: "Commandes", quotes: "Devis", tariffs: "Tarifs",
  actions: "Plan d'action", watch: "Veille",
  analysis: "Analyse", suppliers: "Fournisseurs", knowledge: "Connaissances",
  imports: "Import", accounts: "Comptes", settings: "Réglages",
};

const SUBTITLES: Record<NavigationView, string> = {
  dashboard: "Votre situation commerciale et vos priorités",
  orders: "Bons de commande et factures pro forma",
  quotes: "Devis identifiés dans vos documents",
  tariffs: "Catalogue tarifaire issu des données importées",
  actions: "Priorités datées et argumentées",
  watch: "Ce qui bouge sur vos marchés",
  analysis: "Vos chiffres et vos relations",
  suppliers: "Qui vous approvisionne",
  knowledge: "Ce que NOVA a compris",
  imports: "Déposer vos documents",
  accounts: "Boîte mail et agenda",
  settings: "Seuils d’alerte et suivi des marchés",
};

function CommandBar({ view, storage, onRefresh }: { view: NavigationView; storage: WorkspaceStatus | null; onRefresh: () => void }) {
  const count = storage?.storage?.documents_count ?? 0;
  return (
    <header className="nova-command">
      <div className="nova-command-head">
        <h1 className="nova-command-title">{TITLES[view]}</h1>
        <p className="nova-command-sub">{SUBTITLES[view]}</p>
      </div>
      <div className="nova-command-meta">
        <span className={count > 0 ? "nova-state is-live" : "nova-state"}>
          <span className="nova-state-dot" aria-hidden="true" />
          {count > 0 ? `${count} document${count > 1 ? "s" : ""} lu${count > 1 ? "s" : ""}` : "aucun document"}
        </span>
        <TranslateBadge />
        <button type="button" className="nova-ghost" onClick={onRefresh}>Rafraîchir</button>
      </div>
    </header>
  );
}
export default CommandBar;
