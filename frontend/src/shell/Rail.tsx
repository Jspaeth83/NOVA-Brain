import type { NavigationView } from "../types/navigation";
import { Building2, ClipboardList, FileText, FileUp, LayoutDashboard, Radar, Settings2, Tags, Users } from "lucide-react";
import "./rail-brand.css";

const ITEMS = [
  { key: "dashboard", label: "Centre de décision", icon: LayoutDashboard },
  { key: "orders", label: "Commandes", icon: ClipboardList },
  { key: "quotes", label: "Devis", icon: FileText },
  { key: "tariffs", label: "Tarifs", icon: Tags },
  { key: "watch", label: "Veille", icon: Radar },
  { key: "suppliers", label: "Fournisseurs", icon: Building2 },
  { key: "imports", label: "Import", icon: FileUp },
  { key: "accounts", label: "Comptes", icon: Users },
  { key: "settings", label: "Réglages", icon: Settings2 },
] as const;

type Props = {
  view: NavigationView;
  onSelect: (next: NavigationView) => void;
  busy?: boolean;
  connected?: boolean;
  cloudOnline?: boolean;
  message?: string;
};

export default function Rail({ view, onSelect, busy = false, connected = false, cloudOnline = false, message }: Props) {
  const label = busy ? "Chargement" : connected ? "Moteur actif" : cloudOnline ? "Cloud actif" : "Hors ligne";
  const detail = connected ? "Moteur métier accessible" : cloudOnline ? "Passerelle cloud accessible ; moteur commercial non disponible" : "Connexion indisponible";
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
        <span className={`nova-brand-state${busy ? " is-busy" : connected || cloudOnline ? " is-connected" : ""}`}
          role="status" aria-live="polite" title={message || detail}>
          <span className="nova-brand-state-dot" />
          <span>{label}</span>
        </span>
      </div>
      <div className="nova-rail-items">
        {ITEMS.map(({ key, label: itemLabel, icon: Icon }) => {
          const active = view === key || (key === "dashboard" && (view === "actions" || view === "analysis"));
          return <button type="button" key={key} onClick={() => onSelect(key)}
            className={`nova-rail-item${active ? " is-active" : ""}`}
            title={itemLabel} aria-label={itemLabel} aria-current={active ? "page" : undefined}>
            <span className="nova-sigil" aria-hidden="true"><Icon size={19} strokeWidth={1.8} /></span>
            <span className="nova-rail-label">{itemLabel}</span>
          </button>;
        })}
      </div>
    </nav>
  );
}
