import { useEffect, useState } from "react";

import { getActions } from "../services/actionsService";
import { getBriefing } from "../services/briefingService";

import type { ActionsPlan, Action } from "../types/actions";
import type { Briefing } from "../types/briefing";

/*
 * Centre de decision.
 *
 * FUSION avec le Briefing : les deux vues repondaient a la meme
 * question — que dois-je faire aujourd'hui. Le briefing donne la
 * phrase parlable, le plan donne les gestes. Une seule vue porte
 * desormais les deux, dans cet ordre : on lit, puis on agit.
 *
 * AUCUNE REDONDANCE : le CA, le nombre de fournisseurs et celui
 * des documents ne figurent pas ici. Ils appartiennent a Savoir et
 * a la barre de commandes. Le Centre ne dit que ce qui est
 * actionnable.
 */

function DashboardView({
  onRefresh,
}: {
  onRefresh?: () => void;
}) {
  const [plan, setPlan] = useState<ActionsPlan | null>(null);

  const [briefing, setBriefing] =
    useState<Briefing | null>(null);

  const [error, setError] = useState("");

  const [loading, setLoading] = useState(true);

  const [speaking, setSpeaking] = useState(false);

  useEffect(() => {
    let active = true;

    Promise.all([getActions(), getBriefing()])
      .then(([planValue, briefingValue]) => {
        if (!active) {
          return;
        }

        setPlan(planValue);
        setBriefing(briefingValue);
        setError("");
      })
      .catch((cause) => {
        if (active) {
          setError(
            cause instanceof Error
              ? cause.message
              : "Centre indisponible.",
          );
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  function speak() {
    if (!briefing?.sentence) {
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
      briefing.sentence,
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

  if (error || !plan) {
    return (
      <div className="nova-empty">
        {error || "Centre indisponible."}
      </div>
    );
  }

  const week = plan.week?.actions || [];

  const ownSources = plan.all_actions.filter(
    (action) => action.origin === "veille",
  ).length;

  return (
    <div className="nova-center">
      {briefing?.sentence && (
        <section className="nova-verdict">
          <p className="nova-verdict-text">
            {briefing.sentence}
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
            {plan.week?.label || "Cette semaine"}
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

      {plan.arbitrated?.length > 0 && (
        <details className="nova-watch-details">
          <summary>
            {plan.arbitrated.length} conseil(s) ecarte(s)
            pour cause de contradiction
          </summary>

          <div>
            {plan.arbitrated.map((item, index) => (
              <div key={index}>
                {item.title} — {item.reason}
              </div>
            ))}
          </div>
        </details>
      )}

      {ownSources > 0 && (
        <p className="nova-mode-help">
          {ownSources} action(s) proviennent de la veille :
          leur source est ouverte, vous jugez sur piece.
        </p>
      )}

      {plan.sources_failed?.length > 0 && (
        <details className="nova-watch-details">
          <summary>
            {plan.sources_failed.length} source(s) de veille
            injoignable(s)
          </summary>

          <div>
            {plan.sources_failed.map((name) => (
              <div key={name}>{name}</div>
            ))}
          </div>
        </details>
      )}
    </div>
  );
}

function ActionCard({ action }: { action: Action }) {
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
