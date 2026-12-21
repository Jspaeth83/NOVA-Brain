import type { NavigationView } from "../types/navigation";
import { BarChart3, Building2, ClipboardList, Compass, FileUp, LayoutDashboard, Radar, Target, Users } from "lucide-react";

const ITEMS = [
  { key: "dashboard", label: "Centre", icon: LayoutDashboard },
  { key: "orders", label: "Commandes", icon: ClipboardList },
  { key: "actions", label: "Actions", icon: Target },
  { key: "watch", label: "Veille", icon: Radar },
  { key: "sectors", label: "Marchés", icon: Compass },
  { key: "analysis", label: "Analyse", icon: BarChart3 },
  { key: "suppliers", label: "Fournisseurs", icon: Building2 },
  { key: "imports", label: "Import", icon: FileUp },
  { key: "accounts", label: "Comptes", icon: Users },
] as const;

function Rail({ view, onSelect }: { view: NavigationView; onSelect: (next: NavigationView) => void }) {
  return (
    <nav className="nova-rail" aria-label="Navigation principale">
      <div className="nova-rail-brand" aria-label="NOVA Brain">
        <span className="nova-mark" aria-hidden="true" />
        <span className="nova-wordmark">NOVA</span>
      </div>
      <div className="nova-rail-items">
        {ITEMS.map(({ key, label, icon: Icon }) => (
          <button
            type="button"
            key={key}
            onClick={() => onSelect(key)}
            className={`nova-rail-item${view === key ? " is-active" : ""}`}
            title={label}
            aria-label={label}
            aria-current={view === key ? "page" : undefined}
          >
            <span className="nova-sigil" aria-hidden="true"><Icon size={19} strokeWidth={1.8} /></span>
            <span className="nova-rail-label">{label}</span>
          </button>
        ))}
      </div>
    </nav>
  );
}

export default Rail;
