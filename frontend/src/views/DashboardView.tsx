import { useEffect, useState } from "react";
import { getActionPlan } from "../services/actionsService";
import { getBriefing } from "../services/briefingService";
import { getKnowledgeSummary } from "../services/knowledgeService";
import type { ActionPlan, ActionItem } from "../types/actions";
import type { Briefing } from "../types/briefing";
import type { KnowledgeSummary } from "../types/knowledge";
import BudgetPerformancePanel from "./BudgetPerformancePanel";

function amount(value: number): string {
  return Number.isFinite(value) ? value.toLocaleString("fr-FR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " EUR" : "Non disponible";
}
function count(value: number): string {
  return Number.isFinite(value) ? value.toLocaleString("fr-FR") : "Non disponible";
}
function Metric({ label, value, currency = false }: { label: string; value: number; currency?: boolean }) {
  return <article className="nova-know-card"><span className="nova-know-label">{label}</span><span className="nova-know-value">{currency ? amount(value) : count(value)}</span></article>;
}
function EvidenceAction({ action }: { action: ActionItem }) {
  const sources = (action.sources ?? []).filter((source) => Boolean(source.url || source.evidence));
  if (!sources.length) return null;
  return <article className={action.priority === "haute" ? "nova-signal is-own" : "nova-signal"}>
    <div className="nova-signal-meta"><span className="nova-signal-source">{action.priority}</span>{action.due_label && <span>{action.due_label}</span>}</div>
    <h3 className="nova-signal-title">{action.title}</h3>
    {action.gesture && <p className="nova-signal-summary">{action.gesture}</p>}
    {action.argument && <p className="nova-mode-help">{action.argument}</p>}
    <div className="nova-signal-actions">{sources.map((source, index) => source.url
      ? <a key={index} href={source.url} target="_blank" rel="noreferrer" className="nova-signal-link">{source.media || source.title || "Consulter la source"}</a>
      : <span key={index} className="nova-mode-help">{source.evidence}</span>)}</div>
  </article>;
}

export default function DashboardView({ onRefresh }: { onRefresh?: () => void }) {
  const [plan, setPlan] = useState<ActionPlan | null>(null);
  const [briefing, setBriefing] = useState<Briefing | null>(null);
  const [knowledge, setKnowledge] = useState<KnowledgeSummary | null>(null);
  const [pending, setPending] = useState(true);
  const [error, setError] = useState("");
  const [speaking, setSpeaking] = useState(false);
  useEffect(() => {
    let active = true;
    Promise.allSettled([getKnowledgeSummary(), getActionPlan(), getBriefing()])
      .then(([knowledgeResult, planResult, briefingResult]) => {
        if (!active) return;
        if (knowledgeResult.status === "fulfilled") setKnowledge(knowledgeResult.value);
        if (planResult.status === "fulfilled") setPlan(planResult.value);
        if (briefingResult.status === "fulfilled") setBriefing(briefingResult.value);
        if (knowledgeResult.status === "rejected" && planResult.status === "rejected") setError("Données commerciales indisponibles.");
      }).finally(() => { if (active) setPending(false); });
    return () => { active = false; window.speechSynthesis?.cancel(); };
  }, []);
  function speak() {
    if (!briefing?.spoken || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(briefing.spoken);
    utterance.lang = "fr-FR";
    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(utterance);
  }
  if (pending) return <div className="nova-center">
    <div className="nova-empty">Analyse des documents en cours… Le premier chargement peut prendre quelques minutes.</div>
    <BudgetPerformancePanel />
  </div>;
  if (error) return <div className="nova-center">
    <div className="nova-empty" role="alert">{error}</div>
    <BudgetPerformancePanel />
  </div>;
  const hasDocuments = Boolean(knowledge && knowledge.documents > 0);
  const evidenced = (plan?.week?.actions ?? []).filter((action) => (action.sources ?? []).some((source) => Boolean(source.url || source.evidence)));
  return <div className="nova-center">
    {knowledge && <section className="nova-know">
      <header className="nova-know-head"><h2 className="nova-know-title">Ce que NOVA a identifié</h2><span className="nova-know-note">{knowledge.documents} document(s) analysé(s)</span></header>
      {hasDocuments ? <div className="nova-know-grid">
        <Metric label="Fournisseurs" value={knowledge.suppliers} />
        <Metric label="Clients" value={knowledge.clients} />
        <Metric label="Produits" value={knowledge.products} />
        <Metric label="Lignes de vente" value={knowledge.sales} />
        <Metric label="Commissions identifiées" value={knowledge.commission} currency />
        <Metric label="CA identifié" value={knowledge.revenue} currency />
      </div> : <p className="nova-empty">Aucune donnée documentaire disponible. Importez vos documents pour alimenter les indicateurs.</p>}
    </section>}
    <BudgetPerformancePanel />
    {hasDocuments && briefing?.spoken && <section className="nova-verdict"><p className="nova-verdict-text">{briefing.spoken}</p><div className="nova-verdict-actions"><button type="button" className="nova-primary" onClick={speak} disabled={speaking}>{speaking ? "Lecture…" : "Écouter le briefing"}</button>{onRefresh && <button type="button" className="nova-ghost" onClick={onRefresh}>Rafraîchir</button>}</div></section>}
    <section className="nova-watch-group"><h2>Actions étayées par une source</h2>
      {hasDocuments && evidenced.length > 0 ? evidenced.map((action, index) => <EvidenceAction key={`${action.rank}-${index}`} action={action} />)
        : <p className="nova-empty">Aucune action documentée disponible. NOVA ne présente pas de recommandation sans élément justificatif.</p>}
    </section>
    {(plan?.sources_failed?.length ?? 0) > 0 && <details className="nova-watch-details"><summary>Sources de veille indisponibles</summary><div>{plan?.sources_failed?.map((source) => <div key={source}>{source}</div>)}</div></details>}
  </div>;
}
