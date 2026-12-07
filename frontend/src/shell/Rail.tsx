import type { NavigationView } from "../types/navigation";

/*
 * Rail de navigation.
 *
 * Le Briefing a ete retire : il est fondu dans le Centre de
 * decision. Les Offres ont ete retirees : elles reprenaient les
 * tarifs du catalogue, et deux endroits qui affichent un prix
 * finissent par se contredire. Le Savoir a ete retire : ses
 * compteurs sont desormais dans le Centre, ou ils eclairent
 * l'action au lieu de vivre a part.
 *
 * Le rail ne garde que ce qui ouvre un geste distinct.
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
