import type { NavigationView } from "../types/navigation";

type Props = {
  view: NavigationView;
  documents: number;
  ready: boolean;
  busy?: boolean;
  message?: string;
};

/** Compact status instrument: motion only when an operation is pending. */
export default function Core({ documents, ready, busy = false, message }: Props) {
  const loading = busy || !ready;
  const label = message || (loading ? "Chargement des données" : "NOVA prêt");

  return (
    <aside className={`nova-core nova-core-v2${loading ? " is-loading" : " is-idle"}`} aria-label="État de NOVA Brain">
      <div className="nova-core-v2-symbol" aria-hidden="true">
        <span className="nova-core-v2-ring" />
        <span className="nova-core-v2-letter">N</span>
      </div>
      <div className="nova-core-v2-name">NOVA <span>BRAIN</span></div>
      <div className="nova-core-v2-status" role="status" aria-live="polite">
        <span className="nova-core-v2-dot" />{label}
      </div>
      {ready && !loading && <div className="nova-core-v2-detail">{documents.toLocaleString("fr-FR")} documents indexés</div>}
      {loading && <div className="nova-core-v2-progress" aria-hidden="true"><span /></div>}
    </aside>
  );
}
