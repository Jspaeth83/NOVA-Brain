import type { NavigationView } from "../types/navigation";

/*
 * Rail de navigation.
 *
 * Le Briefing a ete retire : il est fondu dans le Centre de
 * decision. Le compteur de documents a ete retire du bas : il
 * repetait l'information de la barre de commandes.
 */

const ITEMS: Array<{
  key: NavigationView;
  label: string;
  sigil: string;
}> = [
  { key: "dashboard", label: "Centre", sigil: "◉" },
  { key: "orders", label: "Commandes", sigil: "▤" },
  { key: "actions", label: "Actions", sigil: "▶" },
  { key: "watch", label: "Veille", sigil: "◍" },
  { key: "sectors", label: "Marches", sigil: "⬡" },
  { key: "analysis", label: "Analyse", sigil: "◫" },
  { key: "suppliers", label: "Fournisseurs", sigil: "⬢" },
  { key: "offers", label: "Offres", sigil: "◆" },
  { key: "knowledge", label: "Savoir", sigil: "◇" },
  { key: "imports", label: "Import", sigil: "⊕" },
  { key: "accounts", label: "Comptes", sigil: "⊞" },
];

function Rail({
  view,
  onSelect,
}: {
  view: NavigationView;
  onSelect: (next: NavigationView) => void;
}) {
  return (
    <nav className="nova-rail">
      <div className="nova-rail-brand">
        <span className="nova-mark" />
        <span className="nova-wordmark">NOVA</span>
      </div>

      <div className="nova-rail-items">
        {ITEMS.map((item) => (
          <button
            key={item.key}
            onClick={() => onSelect(item.key)}
            className={
              view === item.key
                ? "nova-rail-item is-active"
                : "nova-rail-item"
            }
            title={item.label}
          >
            <span className="nova-sigil">
              {item.sigil}
            </span>

            <span className="nova-rail-label">
              {item.label}
            </span>
          </button>
        ))}
      </div>
    </nav>
  );
}

export default Rail;
