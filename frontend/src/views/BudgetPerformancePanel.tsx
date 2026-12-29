import { useEffect, useState } from "react";
import { getBudgetDashboard } from "../services/budgetService";
import type { BudgetDashboard, BudgetMonth } from "../types/budget";

type Measure = "revenue" | "commission";

function money(value: number | null | undefined): string {
  if (value === null || value === undefined || !Number.isFinite(value)) return "Non disponible";
  return `${value.toLocaleString("fr-FR", { maximumFractionDigits: 2 })} €`;
}

function percent(value: number | null | undefined): string {
  if (value === null || value === undefined || !Number.isFinite(value)) return "—";
  return `${value > 0 ? "+" : ""}${value.toLocaleString("fr-FR", { maximumFractionDigits: 1 })} %`;
}

function monthName(month: number): string {
  return new Date(2026, month - 1, 1).toLocaleDateString("fr-FR", { month: "short" }).replace(".", "");
}

function Metric({ label, value, hint }: { label: string; value: string; hint?: string }) {
  return (
    <article className="nova-know-card">
      <span className="nova-know-label">{label}</span>
      <span className="nova-know-value">{value}</span>
      {hint && <span className="nova-know-hint">{hint}</span>}
    </article>
  );
}

function MonthlyChart({ rows, measure, actualYear, comparisonYear }: {
  rows: BudgetMonth[];
  measure: Measure;
  actualYear: number;
  comparisonYear: number;
}) {
  const currentKey = measure === "revenue" ? "current_revenue" : "current_commission";
  const previousKey = measure === "revenue" ? "previous_revenue" : "previous_commission";
  const currentValues = rows.map((row) => row[currentKey]);
  const previousValues = rows.map((row) => row[previousKey]);
  const maximum = Math.max(1, ...currentValues, ...previousValues);
  const baseline = 154;
  const chartHeight = 128;
  return (
    <div className="overflow-x-auto">
      <div className="mb-3 flex flex-wrap gap-4 text-xs text-slate-400">
        <span><i className="mr-2 inline-block h-2 w-2 rounded-full bg-cyan-400" />{actualYear}</span>
        <span><i className="mr-2 inline-block h-2 w-2 rounded-full bg-slate-500" />{comparisonYear}</span>
      </div>
      <svg
        className="min-w-[680px] w-full"
        viewBox="0 0 720 190"
        role="img"
        aria-label={`Chiffre d'affaires mensuel : ${actualYear} comparé à ${comparisonYear}`}
      >
        <line x1="20" y1={baseline} x2="700" y2={baseline} stroke="#334155" strokeWidth="1" />
        {rows.map((row, index) => {
          const x = 26 + index * 56;
          const currentHeight = currentValues[index] / maximum * chartHeight;
          const previousHeight = previousValues[index] / maximum * chartHeight;
          return (
            <g key={row.month}>
              <title>{`${monthName(row.month)} ${actualYear}: ${money(currentValues[index])}; ${comparisonYear}: ${money(previousValues[index])}`}</title>
              <rect x={x} y={baseline - currentHeight} width="18" height={currentHeight} rx="2" fill="#38e0ff" opacity="0.9" />
              <rect x={x + 20} y={baseline - previousHeight} width="18" height={previousHeight} rx="2" fill="#64748b" opacity="0.8" />
              <text x={x + 19} y="178" textAnchor="middle" fill="#94a3b8" fontSize="10">{monthName(row.month)}</text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}

export default function BudgetPerformancePanel() {
  const [data, setData] = useState<BudgetDashboard | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [attempt, setAttempt] = useState(0);
  const [measure, setMeasure] = useState<Measure>("revenue");
  const [clientSearch, setClientSearch] = useState("");

  useEffect(() => {
    let active = true;
    getBudgetDashboard()
      .then((result) => { if (active) setData(result); })
      .catch((cause: unknown) => {
        if (active) setError(cause instanceof Error ? cause.message : "Analyse du budget indisponible.");
      })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [attempt]);

  if (loading) {
    return <section className="nova-know"><p className="nova-empty">Lecture du budget et consolidation des ventes…</p></section>;
  }
  if (error || !data?.available) {
    return (
      <section className="nova-know">
        <header className="nova-know-head"><h2 className="nova-know-title">Budget & performance commerciale</h2></header>
        <p className="nova-empty" role="alert">{error || data?.message || "Classeur budget indisponible."}</p>
        {error && <button type="button" className="nova-ghost" onClick={() => {
          setLoading(true);
          setError("");
          setAttempt((value) => value + 1);
        }}>Réessayer</button>}
      </section>
    );
  }

  const period = data.period!;
  const kpis = data.kpis!;
  const monthly = data.monthly ?? [];
  const profitability = data.profitability;
  const normalizedSearch = clientSearch.trim().toLocaleLowerCase("fr-FR");
  const clients = (data.clients ?? []).filter((client) => client.name.toLocaleLowerCase("fr-FR").includes(normalizedSearch));

  return (
    <section className="nova-know space-y-6">
      <header className="nova-know-head">
        <div>
          <h2 className="nova-know-title">Cockpit budget & performance</h2>
          <span className="nova-know-note">
            {data.source} · ventes arrêtées au {data.as_of} · fichier mis à jour {data.updated_at ? new Date(data.updated_at).toLocaleString("fr-FR") : "—"}
          </span>
        </div>
        <label className="flex items-center gap-2 text-xs text-slate-400">
          Mesure
          <select className="nova-field-input !w-auto" value={measure} onChange={(event) => setMeasure(event.target.value as Measure)}>
            <option value="revenue">Chiffre d’affaires</option>
            <option value="commission">Commissions</option>
          </select>
        </label>
      </header>

      <div className="nova-know-grid">
        <Metric label={`CA réalisé · ${period.actual_year}`} value={money(kpis.revenue)} hint={`${kpis.transaction_count} lignes de vente`} />
        <Metric label={`Commissions · ${period.actual_year}`} value={money(kpis.commission)} hint={`Taux moyen ${kpis.commission_rate.toLocaleString("fr-FR", { maximumFractionDigits: 1 })} %`} />
        <Metric label={`Évolution vs ${period.comparison_year}`} value={percent(kpis.revenue_change_pct)} hint={`${money(kpis.revenue_change)} sur la période comparable`} />
        <Metric label={`Objectif CA · ${period.target_year}`} value={money(kpis.target_revenue)} hint={`Objectif commissions : ${money(kpis.target_commission)}`} />
      </div>

      <div className="grid gap-5 xl:grid-cols-2">
        <article className="nova-signal">
          <h3 className="nova-signal-title">Tendance mensuelle</h3>
          <p className="nova-mode-help">Réalisé comparé à la même période de l’année précédente. Les mois sans commande apparaissent à zéro.</p>
          <MonthlyChart rows={monthly} measure={measure} actualYear={period.actual_year} comparisonYear={period.comparison_year} />
        </article>
        <article className="nova-signal">
          <h3 className="nova-signal-title">Rentabilité et encaissements</h3>
          <p className="nova-mode-help">Flux issus de l’onglet « Suivi Mensuel »; commissions bancaires sur la période indiquée dans le classeur.</p>
          <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
            <Metric label="CA encaissé" value={money(profitability?.cashflow.collected_revenue)} />
            <Metric label="Revenu net suivi" value={money(profitability?.cashflow.net_income)} />
            <Metric label="Cotisations URSSAF" value={money(profitability?.cashflow.social_contributions)} />
            <Metric label="Frais professionnels" value={money(profitability?.cashflow.professional_expenses)} />
            <Metric label="Commissions enregistrées" value={money(profitability?.bank_reconciliation.registered_commissions)} />
            <Metric label="Écart bancaire" value={money(profitability?.bank_reconciliation.unreconciled)} hint={profitability?.bank_reconciliation.period} />
          </div>
        </article>
      </div>

      <article className="nova-signal">
        <h3 className="nova-signal-title">Projection de fin d’année · {data.forecast?.year}</h3>
        <p className="nova-mode-help">{data.forecast?.method}</p>
        <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
          <Metric label="CA annualisé" value={money(data.forecast?.linear_revenue)} />
          <Metric label="Commissions annualisées" value={money(data.forecast?.linear_commission)} />
          <Metric label="Projection du classeur" value={money(data.forecast?.workbook_commission)} hint="Commissions · Pilotage commercial" />
          <Metric label={`Objectif suivant · ${period.target_year}`} value={money(kpis.target_commission)} hint={`CA cible : ${money(kpis.target_revenue)}`} />
        </div>
      </article>

      <article className="nova-signal">
          <h3 className="nova-signal-title">CA mensuel et budget {period.target_year}</h3>
          <div className="overflow-x-auto">
            <table className="mt-3 min-w-[680px] w-full text-left text-sm">
              <thead className="text-xs uppercase tracking-wide text-slate-400">
                <tr><th className="py-2">Mois</th><th>{period.comparison_year} CA</th><th>{period.actual_year} CA</th><th>Écart annuel</th><th>{period.target_year} objectif CA</th><th>{period.target_year} objectif comm.</th></tr>
              </thead>
              <tbody>
                {monthly.map((row) => (
                  <tr key={row.month} className="border-t border-slate-700/60">
                    <th className="py-2 font-medium">{monthName(row.month)}</th>
                    <td>{money(row.previous_revenue)}</td>
                    <td>{money(row.current_revenue)}</td>
                    <td>{money(row.current_revenue - row.previous_revenue)}</td>
                    <td>{money(row.target_revenue)}</td>
                    <td>{money(row.target_commission)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
      </article>

      <div className="grid gap-5 xl:grid-cols-2">
        <article className="nova-signal">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h3 className="nova-signal-title">Portefeuille clients</h3>
            <input
              className="nova-field-input !w-64"
              type="search"
              value={clientSearch}
              onChange={(event) => setClientSearch(event.target.value)}
              placeholder="Filtrer les clients"
              aria-label="Filtrer les clients"
            />
          </div>
          <div className="max-h-96 overflow-auto">
            <table className="mt-3 min-w-[560px] w-full text-left text-sm">
              <thead className="sticky top-0 bg-slate-950 text-xs uppercase tracking-wide text-slate-400">
                <tr><th className="py-2">Client</th><th>CA</th><th>Évolution</th><th>Dernière vente</th><th>Fournisseurs</th></tr>
              </thead>
              <tbody>
                {clients.slice(0, 15).map((client) => (
                  <tr key={client.name} className="border-t border-slate-700/60">
                    <th className="py-2 font-medium">{client.name}</th>
                    <td>{money(client.revenue)}</td>
                    <td>{percent(client.change_pct)}</td>
                    <td>{client.last_order || "—"}</td>
                    <td>{client.suppliers.join(", ") || "—"}</td>
                  </tr>
                ))}
                {!clients.length && <tr><td className="py-3 text-slate-400" colSpan={5}>Aucun client correspondant.</td></tr>}
              </tbody>
            </table>
          </div>
        </article>
        <article className="nova-signal">
          <h3 className="nova-signal-title">Fournisseurs : poids réel et objectifs</h3>
          <div className="max-h-96 overflow-auto">
            <table className="mt-3 min-w-[520px] w-full text-left text-sm">
              <thead className="sticky top-0 bg-slate-950 text-xs uppercase tracking-wide text-slate-400">
                <tr><th className="py-2">Fournisseur</th><th>CA {period.actual_year}</th><th>Part CA</th><th>Objectif CA {period.target_year}</th><th>Obj. commissions</th></tr>
              </thead>
              <tbody>
                {(data.supplier_targets ?? []).map((target) => {
                  const actual = (data.suppliers ?? []).find((row) => row.name.toLocaleLowerCase("fr-FR") === target.name.toLocaleLowerCase("fr-FR"));
                  return (
                    <tr key={target.name} className="border-t border-slate-700/60">
                      <th className="py-2 font-medium">{target.name}</th>
                      <td>{money(actual?.revenue ?? 0)}</td>
                      <td>{percent(actual?.share)}</td>
                      <td>{money(target.target_revenue)}</td>
                      <td>{money(target.target_commission)}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </article>
      </div>

      <div className="grid gap-5 xl:grid-cols-2">
        <article className="nova-signal">
          <h3 className="nova-signal-title">Relances à examiner</h3>
          <p className="nova-mode-help">Classement indicatif à partir des écarts de CA du classeur, pas une prévision de revenu récupérable.</p>
          {(data.opportunities ?? []).length ? (data.opportunities ?? []).map((item) => (
            <div key={item.client} className="border-t border-slate-700/60 py-3">
              <div className="flex flex-wrap justify-between gap-2">
                <strong>{item.client}</strong>
                <span className="text-amber-300">{money(item.revenue_at_risk)} d’écart de référence</span>
              </div>
              <p className="nova-mode-help">{item.title} · {item.detail} Dernière vente : {item.last_order || "—"}.</p>
            </div>
          )) : <p className="nova-empty">Aucun recul client par rapport à la période comparable.</p>}
        </article>
        <article className="nova-signal">
          <h3 className="nova-signal-title">Plan commercial et alertes du classeur</h3>
          <p className="nova-mode-help">{data.pipeline?.message}</p>
          <p className="my-3 text-sm text-slate-300">
            Objectif « nouveaux fournisseurs / prospection » pour {period.target_year}: {money(kpis.target_prospecting_revenue)} de CA · {money(kpis.target_prospecting_commission)} de commissions.
          </p>
          {(data.alerts ?? []).map((alert) => (
            <div key={`${alert.title}-${alert.due_date}`} className="border-t border-slate-700/60 py-3">
              <strong className={alert.level === "warning" ? "text-amber-300" : "text-slate-200"}>{alert.title}</strong>
              <p className="nova-mode-help">{alert.detail}{alert.due_date ? ` · Échéance ${alert.due_date}` : ""}</p>
            </div>
          ))}
          <p className="mt-3 border-t border-slate-700/60 pt-3 text-xs text-slate-400">{data.data_quality?.message}</p>
        </article>
      </div>
    </section>
  );
}
