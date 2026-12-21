import type { NavigationView } from "../types/navigation";
import { Building2, ClipboardList, Compass, FileUp, LayoutDashboard, Radar, Tags, Users } from "lucide-react";
import "./rail-brand.css";

const ITEMS = [
  { key: "dashboard", label: "Centre de décision", icon: LayoutDashboard },
  { key: "orders", label: "Commandes", icon: ClipboardList },
  { key: "tariffs", label: "Tarifs", icon: Tags },
  { key: "watch", label: "Veille", icon: Radar },
  { key: "sectors", label: "Marchés", icon: Compass },
  { key: "suppliers", label: "Fournisseurs", icon: Building2 },
  { key: "imports", label: "Import", icon: FileUp },
  { key: "accounts", label: "Comptes", icon: Users },
] as const;

type Props = {
  view: NavigationView;
  onSelect: (next: NavigationView) => void;
  busy?: boolean;
  connected?: boolean;
  message?: string;
};

export default function Rail({ view, onSelect, busy = false, connected = false, message }: Props) {
  return (
    <nav className="nova-rail" aria-label="Navigation principale">
      <div className="nova-rail-brand">
        <button type="button" className="nova-brand-button" onClick={() => onSelect("dashboard")}
          aria-label="Retour au centre de décision" title="Centre de décision">
          <span className={`nova-brand-emblem${busy ? " is-busy" : ""}`} aria-hidden="true">
            <span>N</span><span className="nova-brand-accent" />
          </span>
          <span className="nova-wordmark">NOVA</span>
          <span className="nova-brand-caption">BRAIN</span>
        </button>
        <span className={`nova-brand-state${busy ? " is-busy" : connected ? " is-connected" : ""}`}
          role="status" aria-live="polite" title={message || (busy ? "Traitement en cours" : connected ? "Connecté" : "Connexion indisponible")}>
          <span className="nova-brand-state-dot" />
          <span>{busy ? "Chargement" : connected ? "Connecté" : "Hors ligne"}</span>
        </span>
      </div>
      <div className="nova-rail-items">
        {ITEMS.map(({ key, label, icon: Icon }) => {
          const active = view === key || (key === "dashboard" && (view === "actions" || view === "analysis"));
          return <button type="button" key={key} onClick={() => onSelect(key)}
            className={`nova-rail-item${active ? " is-active" : ""}`}
            title={label} aria-label={label} aria-current={active ? "page" : undefined}>
            <span className="nova-sigil" aria-hidden="true"><Icon size={19} strokeWidth={1.8} /></span>
            <span className="nova-rail-label">{label}</span>
          </button>;
        })}
      </div>
    </nav>
  );
}
