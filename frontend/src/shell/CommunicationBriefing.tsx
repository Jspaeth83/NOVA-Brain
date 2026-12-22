import { useEffect, useState } from "react";
import { apiGet } from "../services/apiClient";

type Item = { subject: string; sender: string; date: string; source: string; reason: string };
type Briefing = { summary: { messages: number; professional: number; urgent: number; unclassified: number }; urgent_items: Item[]; social_posts: unknown[]; social_status: string; errors: string[] };

export default function CommunicationBriefing() {
  const [data, setData] = useState<Briefing | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  async function refresh() {
    setLoading(true); setError("");
    try { setData(await apiGet<Briefing>("/accounts/briefing")); }
    catch (e) { setError(e instanceof Error ? e.message : "Briefing indisponible"); }
    finally { setLoading(false); }
  }
  useEffect(() => { void refresh(); }, []);
  return <section className="nova-orders-section" aria-label="Briefing des communications">
    <h2>Briefing communications</h2>
    <p className="nova-mode-help">Résumé fondé uniquement sur les messages importés et les règles de tri configurées.</p>
    <button type="button" disabled={loading} onClick={() => void refresh()}>Actualiser le briefing</button>
    {loading && <p role="status">Analyse des messages…</p>}
    {error && <p role="alert">{error}</p>}
    {data && <>
      <p>{data.summary.messages} messages analysés · {data.summary.urgent} urgences signalées · {data.summary.unclassified} non classés</p>
      {data.urgent_items.length === 0 && <p>Aucune urgence identifiée dans les messages disponibles.</p>}
      {data.urgent_items.map((item, index) => <article key={`${item.sender}-${item.date}-${index}`} className="nova-signal is-own">
        <h3>{item.subject}</h3>
        <p>{item.sender} {item.date && `· ${item.date}`}</p>
        <small>{item.reason} · Source : export de messagerie</small>
      </article>)}
      <p className="nova-mode-help">Réseaux sociaux : {data.social_status}</p>
      {data.errors?.length > 0 && <p role="alert">Certaines sources n'ont pas pu être lues.</p>}
    </>}
  </section>;
}
