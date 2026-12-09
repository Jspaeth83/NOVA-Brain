import { useEffect, useState } from "react";

import { getActionPlan } from "../services/actionsService";
import { getBriefing } from "../services/briefingService";
import { getKnowledgeSummary } from "../services/knowledgeService";
import { refreshAnalysis } from "../services/actionsService";

import type { ActionPlan, ActionItem } from "../types/actions";
import type { Briefing } from "../types/briefing";
import type { KnowledgeSummary } from "../types/knowledge";

/*
 * Centre de decision.
 *
 * UNE SEULE VUE DE PILOTAGE, EN QUATRE TEMPS :
 *
 *   1. ce que NOVA sait — fournisseurs, clients, produits,
 *      lignes de vente, commissions, chiffre d'affaires ;
 *   2. les reperes chiffres — potentiel des priorites, visites
 *      a programmer, actions de developpement ;
 *   3. la phrase parlable du briefing ;
 *   4. les gestes, numerotes, avec leur echeance et leur gain.
 *
 * AUCUN PRIX N'EST INVENTE, AUCUN COMPTEUR N'EST DECORATIF :
 * sans documents, l'ecran le dit au lieu d'afficher des zeros.
 *
 * CE QU'ELLE FAIT REMONTER, ET POURQUOI :
 *
 * `onReading` dit a la coquille si la memoire est en cours de
 * construction. La couronne du noyau s'en sert pour tourner tant
 * que la lecture dure, au lieu de s'arreter des que /workspace
 * repond — ce qui la faisait s'immobiliser avant que le Centre
 * soit rempli.
 */

const TIMEOUT = 8000;

function withDeadline<T>(work: Promise<T>): Promise<T> {
  return Promise.race([
    work,
    new Promise<T>((_, reject) => {
      window.setTimeout(
        () => reject(new Error("Delai depasse.")),
        TIMEOUT,
      );
    }),
  ]);
}

function money(value: number): string {
  return value.toLocaleString("fr-FR", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

function whole(value: number): string {
  return value.toLocaleString("fr-FR", {
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  });
}

function DashboardView({
  onRefresh,
  onReading,
}: {
  onRefresh?: () => void;
  onReading?: (value: boolean) => void;
}) {
  const [plan, setPlan] = useState<ActionPlan | null>(null);

  const [briefing, setBriefing] =
    useState<Briefing | null>(null);

  const [knowledge, setKnowledge] =
    useState<KnowledgeSummary | null>(null);

  const [error, setError] = useState("");

  const [loading, setLoading] = useState(true);

  const [speaking, setSpeaking] = useState(false);

  const [showAll, setShowAll] = useState(false);

  const [busy, setBusy] = useState(false);

  const [seconds, setSeconds] = useState(0);

  useEffect(() => {
    let active = true;

    /*
     * La lecture commence : la couronne doit tourner.
     */
    onReading?.(true);

    withDeadline(getActionPlan())
      .then((value) => {
        if (active) {
          setPlan(value);
        }
      })
      .catch(() => {
        if (active) {
          setError("Centre indisponible.");
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);

          /*
           * La memoire est servie : la couronne s'arrete.
           */
          onReading?.(false);
        }
      });

    withDeadline(getBriefing())
      .then((value) => {
        if (active) {
          setBriefing(value);
        }
      })
      .catch(() => {
        /* Le brief est un confort : son absence ne casse rien. */
      });

    withDeadline(getKnowledgeSummary())
      .then((value) => {
        if (active) {
          setKnowledge(value);
        }
      })
      .catch(() => {
        /* Les compteurs eclaircissent, ils ne conditionnent rien. */
      });

    return () => {
      active = false;
    };
    /*
     * onReading est volontairement hors des dependances : la
     * fonction vient de la coquille et ne change pas. L'y mettre
     * relancerait le chargement a chaque rendu.
     */
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  /*
   * Le compteur ne tourne que pendant l'attente : c'est lui qui
   * montre que l'application n'est pas figee, alors que le
   * recalcul dure plusieurs dizaines de secondes sur un dossier
   * complet.
   */
  useEffect(() => {
    if (!busy) {
      return;
    }

    const timer = window.setInterval(() => {
      setSeconds((value) => value + 1);
    }, 1000);

    return () => {
      window.clearInterval(timer);
    };
  }, [busy]);

  /*
   * Recalcul force, puis relecture de tout ce que la vue
   * affiche : le plan, le brief et les compteurs viennent tous
   * de la meme memoire, recalculee d'un bloc.
   */
  async function reanalyse() {
    setBusy(true);
    setSeconds(0);
    setError("");

    /*
     * Un recalcul, c'est une lecture complete : la couronne
     * repart pour un tour.
     */
    onReading?.(true);

    try {
      await refreshAnalysis();

      const [planValue, briefingValue, knowledgeValue] =
        await Promise.all([
          getActionPlan(),
          getBriefing(),
          getKnowledgeSummary(),
        ]);

      setPlan(planValue);
      setBriefing(briefingValue);
      setKnowledge(knowledgeValue);
    } catch (cause) {
      setError(
        cause instanceof Error
          ? cause.message
          : "Analyse impossible.",
      );
    } finally {
      setBusy(false);

      onReading?.(false);
    }
  }

  function speak() {
    const phrase = briefing?.spoken;

    if (!phrase) {
      return;
    }

    if (
      typeof window === "undefined" ||
      !("speechSynthesis" in window)
    ) {
      return;
    }

    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(
      phrase,
    );

    utterance.lang = "fr-FR";

    utterance.onend = () => setSpeaking(false);

    setSpeaking(true);

    window.speechSynthesis.speak(utterance);
  }

  if (loading) {
    return (
      <div className="nova-empty">
        Lecture de la situation...
      </div>
    );
  }

  if (error && !knowledge && !plan) {
    return (
      <div className="nova-empty">
        {error || "Centre indisponible."}
      </div>
    );
  }

  const week = plan?.week?.actions || [];

  const displayed = showAll
    ? plan?.all_actions || []
    : week;

  const fromVeille = (plan?.all_actions || []).filter(
    (action) => action.origin === "veille",
  ).length;

  const arbitrated = plan?.arbitrated || [];

  const failed = plan?.sources_failed || [];

  const empty = knowledge
    ? knowledge.documents === 0
    : true;

  return (
    <div className="nova-center">
      {knowledge && (
        <section className="nova-know">
          <header className="nova-know-head">
            <h2 className="nova-know-title">
              Ce que NOVA sait
            </h2>

            <span className="nova-know-note">
              {empty
                ? "Aucun document lu : rien a mesurer."
                : `${knowledge.documents} document${
                    knowledge.documents > 1 ? "s" : ""
                  } lu${
                    knowledge.documents > 1 ? "s" : ""
                  }`}
            </span>
          </header>

          <div className="nova-know-grid">
            <KnowCard
              label="Fournisseurs"
              value={knowledge.suppliers}
              hint="Qui vous approvisionne"
            />

            <KnowCard
              label="Clients"
              value={knowledge.clients}
              hint="Qui vous achete"
            />

            <KnowCard
              label="Produits"
              value={knowledge.products}
              hint="References au catalogue"
            />

            <KnowCard
              label="Lignes de vente"
              value={knowledge.sales}
              hint="Operations lues"
            />

            <KnowCard
              label="Commissions"
              value={knowledge.commission}
              money
              hint="Dont 0 encaisse"
            />

            <KnowCard
              label="CA identifie"
              value={knowledge.revenue}
              money
              hint="Chiffre d'affaires suivi"
            />
          </div>
        </section>
      )}

      {plan && plan.total_actions > 0 && (
        <section className="nova-know">
          <header className="nova-know-head">
            <h2 className="nova-know-title">
              Vos reperes
            </h2>

            <span className="nova-know-note">
              {plan.total_actions} action
              {plan.total_actions > 1 ? "s" : ""} -{" "}
              {plan.priority_count} en priorite haute
            </span>
          </header>

          <div className="nova-know-grid">
            <KnowCard
              label="Potentiel des priorites"
              value={Math.round(plan.estimated_potential)}
              money
              hint="Gain estime des 5 premieres"
            />

            <KnowCard
              label="Visites"
              value={plan.kind_counts.visite ?? 0}
              hint="A programmer"
            />

            <KnowCard
              label="Developpement"
              value={plan.kind_counts.developpement ?? 0}
              hint="Clients a ouvrir"
            />

            <KnowCard
              label="Diversification"
              value={plan.kind_counts.diversification ?? 0}
              hint="Rayons a elargir"
            />

            <KnowCard
              label="Fidelisation"
              value={plan.kind_counts.fidelisation ?? 0}
              hint="Clients a garder"
            />
          </div>
        </section>
      )}

      {briefing?.spoken && (
        <section className="nova-verdict">
          <p className="nova-verdict-text">
            {briefing.spoken}
          </p>

          <div className="nova-verdict-actions">
            <button
              className="nova-primary"
              onClick={speak}
              disabled={speaking}
            >
              {speaking
                ? "Lecture..."
                : "Ecouter le briefing"}
            </button>

            <button
              className="nova-ghost"
              onClick={reanalyse}
              disabled={busy}
            >
              {busy
                ? `Analyse... ${seconds} s`
                : "Relancer l'analyse"}
            </button>

            {onRefresh && (
              <button
                className="nova-ghost"
                onClick={onRefresh}
              >
                Rafraichir
              </button>
            )}
          </div>

          {busy && (
            <p className="nova-mode-help">
              NOVA relit vos documents et reconstruit sa memoire.
              Sur un dossier complet, cela demande plusieurs
              dizaines de secondes. La prochaine ouverture sera
              immediate : le resultat est mis en cache.
            </p>
          )}
        </section>
      )}

      {week.length > 0 && (
        <section className="nova-watch-group">
          <header className="nova-know-head">
            <h2>
              {showAll
                ? "Toutes les actions"
                : `${plan?.week?.label || "Cette semaine"} - vos priorites`}
            </h2>

            {plan && plan.total_actions > week.length && (
              <button
                className="nova-ghost"
                onClick={() => setShowAll((value) => !value)}
              >
                {showAll
                  ? "Voir les priorites"
                  : `Voir les ${plan.total_actions} actions`}
              </button>
            )}
          </header>

          {displayed.map((action) => (
            <ActionCard
              key={action.rank}
              action={action}
            />
          ))}
        </section>
      )}

      {week.length === 0 && (
        <div className="nova-empty">
          Aucune action prioritaire. Importez des documents
          ou elargissez vos rayons de veille.
        </div>
      )}

      {arbitrated.length > 0 && (
        <details className="nova-watch-details">
          <summary>
            {arbitrated.length} conseil(s) ecarte(s)
            pour cause de contradiction
          </summary>

          <div>
            {arbitrated.map((item, index) => (
              <div key={index}>
                {item.title} — {item.reason}
              </div>
            ))}
          </div>
        </details>
      )}

      {fromVeille > 0 && (
        <p className="nova-mode-help">
          {fromVeille} action(s) proviennent de la veille :
          leur source est ouverte, vous jugez sur piece.
        </p>
      )}

      {failed.length > 0 && (
        <details className="nova-watch-details">
          <summary>
            {failed.length} source(s) de veille
            injoignable(s)
          </summary>

          <div>
            {failed.map((name) => (
              <div key={name}>{name}</div>
            ))}
          </div>
        </details>
      )}
    </div>
  );
}

function KnowCard({
  label,
  value,
  money: isMoney,
  hint,
}: {
  label: string;
  value: number;
  money?: boolean;
  hint?: string;
}) {
  return (
    <article className="nova-know-card">
      <span className="nova-know-label">
        {label}
      </span>

      <span className="nova-know-value">
        {isMoney ? money(value) : whole(value)}

        {isMoney && (
          <span className="nova-know-unit"> EUR</span>
        )}
      </span>

      {hint && (
        <span className="nova-know-hint">{hint}</span>
      )}
    </article>
  );
}

function ActionCard({ action }: { action: ActionItem }) {
  const sources = action.sources || [];

  return (
    <article
      className={
        action.priority === "haute"
          ? "nova-signal is-own"
          : "nova-signal"
      }
    >
      <div className="nova-signal-meta">
        <span className="nova-signal-rank">
          {action.rank}
        </span>

        <span className="nova-signal-source">
          {action.priority}
        </span>

        {action.due_label && (
          <span>{action.due_label}</span>
        )}

        {action.origin === "veille" && (
          <span className="nova-tag">veille</span>
        )}

        {action.potential > 0 && (
          <span className="nova-tag">
            {whole(action.potential)} EUR
          </span>
        )}
      </div>

      <h3 className="nova-signal-title">
        {action.title}
      </h3>

      {action.why && (
        <p className="nova-signal-summary">
          {action.why}
        </p>
      )}

      {action.gesture && (
        <p className="nova-signal-summary">
          {action.gesture}
        </p>
      )}

      {action.argument && (
        <p className="nova-mode-help">
          {action.argument}
        </p>
      )}

      {sources.length > 0 && (
        <div className="nova-signal-actions">
          {sources.map((source, index) =>
            source.url ? (
              <a
                key={index}
                href={source.url}
                target="_blank"
                rel="noreferrer"
                className="nova-signal-link"
              >
                {source.media || source.title}
              </a>
            ) : (
              <span
                key={index}
                className="nova-mode-help"
              >
                {source.evidence || source.media}
              </span>
            ),
          )}
        </div>
      )}
    </article>
  );
}

export default DashboardView;
