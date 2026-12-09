import type { NavigationView } from "../types/navigation";

/*
 * Rail de navigation.
 *
 * CE QU'IL PORTE MAINTENANT : huit vues, chacune ouvrant un
 * geste distinct — commander, consulter ses tarifs, suivre la
 * veille, choisir ses rayons, ouvrir un dossier fournisseur,
 * importer, connecter.
 *
 * CE QU'IL NE PORTE PLUS :
 *
 *   - Briefing, fondu dans le Centre ;
 *   - Savoir, dont les compteurs sont dans le Centre ;
 *   - Actions, dont le plan est dans le Centre ;
 *   - Analyse, dont les chiffres sont dans le Centre et dont le
 *     recalcul est un bouton du Centre ;
 *   - Offres, qui reprenait les tarifs. La vue Tarifs la
 *     remplace, mais avec une autre promesse : elle ne vend pas,
 *     elle montre ce que les fournisseurs ont envoye, et ouvre
 *     le document d'origine d'un clic.
 */

const ITEMS: Array<{
  key: NavigationView;
  label: string;
  sigil: string;
}> = [
  { key: "dashboard", label: "Centre", sigil: "◉" },
  { key: "orders", label: "Commandes", sigil: "▤" },
  { key: "tarifs", label: "Tarifs", sigil: "◈" },
  { key: "watch", label: "Veille", sigil: "◍" },
  { key: "sectors", label: "Marches", sigil: "⬡" },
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
