import { useEffect, useState } from "react";
import type { ActionItem, ActionPlan } from "../types/actions";
import { getActionPlan } from "../services/actionsService";

function hasEvidence(action: ActionItem): boolean {
  return (action.sources ?? []).some((source) => Boolean(source.url || source.evidence));
}

function ActionCard({ action }: { action: ActionItem }) {
  const sources = (action.sources ?? []).filter((source) => Boolean(source.url || source.evidence));
  return <article className="nova-signal">
    <div className="nova-signal-meta"><span className="nova-signal-source">{action.priority}</span>{action.due_label && <span>{action.due_label}</span>}</div>
    <h3 className="nova-signal-title">{action.title}</h3>
    {action.why && <p className="nova-mode-help">{action.why}</p>}
    {action.gesture && <p className="nova-signal-summary">{action.gesture}</p>}
    {action.argument && <p className="nova-mode-help">{action.argument}</p>}
    <div className="nova-signal-actions">{sources.map((source, index) => source.url
      ? <a className="nova-signal-link" key={index} href={source.url} target="_blank" rel="noreferrer">{source.title || source.media || "Voir la source"}</a>
      : <span className="nova-mode-help" key={index}>{source.evidence}</span>)}</div>
  </article>;
}

export default function ActionsView() {
  const [plan, setPlan] = useState<ActionPlan | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [showAll, setShowAll] = useState(false);
  useEffect(() => {
    let active = true;
    getActionPlan().then((result) => { if (active) setPlan(result); })
      .catch(() => { if (active) setError("Impossible de charger les actions calculées par NOVA."); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);
  if (loading) return <p className="nova-empty" role="status">Chargement des actions…</p>;
  if (error) return <p className="nova-empty" role="alert">{error}</p>;
  const all = (plan?.all_actions ?? []).filter(hasEvidence);
  const weekly = (plan?.week?.actions ?? []).filter(hasEvidence);
  const displayed = showAll ? all : weekly;
  return <section className="nova-center">
    <header className="nova-know-head"><div><h2 className="nova-know-title">Plan d'action documenté</h2><p className="nova-mode-help">Seules les actions disposant d'une source ou d'une preuve explicite sont affichées.</p></div>
      <button type="button" className="nova-ghost" onClick={() => setShowAll((value) => !value)}>{showAll ? "Cette semaine" : "Toutes les actions"}</button>
    </header>
    {displayed.length ? displayed.map((action, index) => <ActionCard key={`${action.rank}-${index}`} action={action} />)
      : <p className="nova-empty">Aucune action justifiée disponible. Les suggestions sans preuve ne sont pas présentées comme des décisions.</p>}
  </section>;
}
