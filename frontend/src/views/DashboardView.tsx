import { useEffect, useState } from "react";

import { getActionPlan } from "../services/actionsService";
import { getBriefing } from "../services/briefingService";
import { getKnowledgeSummary } from "../services/knowledgeService";

import type { ActionPlan, ActionItem } from "../types/actions";
import type { Briefing } from "../types/briefing";
import type { KnowledgeSummary } from "../types/knowledge";

/*
 * Centre de decision.
 *
 * TROIS CHOSES, DANS CET ORDRE :
 *
 *   1. ce que NOVA a compris — fournisseurs, clients, produits,
 *      lignes de vente, commissions, chiffre d'affaires ;
 *   2. la phrase parlable du briefing ;
 *   3. les gestes a faire, avec leur source quand elle existe.
 *
 * LE BLOC SAVOIR N'EST PAS UNE DECORATION : chaque compteur dit
 * sur quoi repose le conseil lu juste apres. Sans documents, il
 * n'y a rien a conseiller — l'interface le dit plutot que
 * d'afficher des zeros muets.
 *
 * AUCUNE REDONDANCE : le nombre de documents reste dans la barre
 * de commandes, ou il vaut pour toutes les vues.
 *
 * CHAQUE APPEL EST INDEPENDANT : si le briefing manque, les
 * actions restent ; si le savoir manque, le reste reste. Un
 * backend muet donne un message au bout de huit secondes, jamais
 * un ecran de chargement eternel.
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

function DashboardView({
  onRefresh,
}: {
  onRefresh?: () => void;
}) {
  const [plan, setPlan] = useState<ActionPlan | null>(null);

  const [briefing, setBriefing] =
    useState<Briefing | null>(null);

  const [knowledge, setKnowledge] =
    useState<KnowledgeSummary | null>(null);

  const [error, setError] = useState("");

  const [loading, setLoading] = useState(true);

  const [speaking, setSpeaking] = useState(false);

  useEffect(() => {
    let active = true;

    /*
     * Les trois appels partent ensemble et echouent separement :
     * un seul suffit a peupler sa part de l'ecran.
     */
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
        /* Les compteurs sont un eclairage, pas un prealable. */
      });

    return () => {
      active = false;
    };
  }, []);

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

  if (error && !knowledge) {
    return (
      <div className="nova-empty">
        {error || "Centre indisponible."}
      </div>
    );
  }

  const week = plan?.week?.actions || [];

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

            {onRefresh && (
              <button
                className="nova-ghost"
                onClick={onRefresh}
              >
                Rafraichir
              </button>
            )}
          </div>
        </section>
      )}

      {week.length === 0 && (
        <div className="nova-empty">
          Aucune action prioritaire. Importez des documents
          ou elargissez vos rayons de veille.
        </div>
      )}

      {week.length > 0 && (
        <section className="nova-watch-group">
          <h2>
            {plan?.week?.label || "Cette semaine"}
            {" · "}
            {week.length} action
            {week.length > 1 ? "s" : ""}
          </h2>

          {week.map((action) => (
            <ActionCard
              key={action.rank}
              action={action}
            />
          ))}
        </section>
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
        {isMoney
          ? money(value)
          : value.toLocaleString("fr-FR")}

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
            {Math.round(action.potential)} EUR
          </span>
        )}
      </div>

      <h3 className="nova-signal-title">
        {action.title}
      </h3>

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
