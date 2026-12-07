import { useEffect, useState } from "react";

import type { WatchResult, WatchSignal } from "../types/watch";

import { getWatch } from "../services/watchService";
import { translateText } from "../services/translateService";

export default function WatchView() {
  const [watch, setWatch] = useState<WatchResult | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;

    getWatch()
      .then((value) => {
        if (active) {
          setWatch(value);
          setError("");
        }
      })
      .catch((cause) => {
        if (active) {
          setError(
            cause instanceof Error
              ? cause.message
              : "Veille indisponible",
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

  if (loading) {
    return (
      <div className="nova-empty">
        Lecture des flux en cours...
      </div>
    );
  }

  if (error || !watch) {
    return (
      <div className="nova-empty">
        {error || "Veille indisponible."}
      </div>
    );
  }

  const own = watch.signals.filter((s) => s.our_business);
  const others = watch.signals.filter((s) => !s.our_business);

  return (
    <div className="nova-watch">
      <p className="nova-lead-text">
        {watch.signals.length} signal(aux) retenu(s) -{" "}
        {watch.sources_tested.length} source(s) lue(s) -{" "}
        {watch.suppliers_checked ?? 0} fournisseur(s) surveille(s)
        {watch.discarded
          ? ` - ${watch.discarded} article(s) hors rayon`
          : ""}
      </p>

      {own.length > 0 && (
        <section className="nova-watch-group">
          <h2>
            Signaux qui vous concernent ({own.length})
          </h2>

          <p className="nova-mode-help">
            Ces articles mentionnent un fournisseur, une maison
            ou un client de votre portefeuille.
          </p>

          {own.map((signal) => (
            <Signal
              key={signal.rank}
              signal={signal}
              highlight
            />
          ))}
        </section>
      )}

      {others.length > 0 && (
        <section className="nova-watch-group">
          <h2>Par rayon ({others.length})</h2>

          {others.map((signal) => (
            <Signal key={signal.rank} signal={signal} />
          ))}
        </section>
      )}

      {watch.signals.length === 0 && (
        <div className="nova-empty">
          Aucun article ne correspond a vos rayons pour le moment.
          {" "}
          {watch.discarded
            ? `${watch.discarded} article(s) ont ete ecartes faute de rayon correspondant.`
            : ""}
        </div>
      )}

      {(watch.sources_failed.length > 0 ||
        watch.errors.length > 0) && (
        <details className="nova-watch-details">
          <summary>
            Sources injoignables et details techniques
          </summary>

          <div>
            {watch.sources_failed.length > 0 && (
              <p>
                Flux sans reponse :{" "}
                {watch.sources_failed.join(", ")}
              </p>
            )}

            {watch.errors.map((message, index) => (
              <div key={index}>{message}</div>
            ))}

            <p className="nova-mode-help">{watch.note}</p>
          </div>
        </details>
      )}
    </div>
  );
}

/*
 * Un article de veille.
 *
 * L'ORIGINAL FAIT FOI : le titre et le resume restent affiches
 * tels que la source les publie. La traduction est un confort,
 * propose seulement sur les articles non francophones, et elle
 * s'affiche SOUS l'original, jamais a sa place.
 */

function Signal({
  signal,
  highlight,
}: {
  signal: WatchSignal;
  highlight?: boolean;
}) {
  const [translation, setTranslation] = useState("");
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState("");

  async function translate() {
    setBusy(true);
    setNote("");

    try {
      const result = await translateText(
        `${signal.title}. ${signal.summary}`,
        signal.lang || "en",
      );

      if (result.success && result.translated) {
        setTranslation(result.translated);

        if (result.note) {
          setNote(result.note);
        }
      } else {
        setNote(
          result.message || "Traduction indisponible.",
        );
      }
    } catch {
      setNote("Traduction impossible.");
    } finally {
      setBusy(false);
    }
  }

  const tags = signal.tags || [];

  return (
    <article
      className={
        highlight
          ? "nova-signal is-own"
          : "nova-signal"
      }
    >
      <div className="nova-signal-meta">
        <span className="nova-signal-source">
          {signal.source}
        </span>

        {signal.date && <span>{signal.date}</span>}

        {signal.sector_label && (
          <span className="nova-tag">
            {signal.sector_label}
          </span>
        )}

        {signal.lang && signal.lang !== "fr" && (
          <span className="nova-lang">
            {signal.lang.toUpperCase()}
          </span>
        )}

        {tags.map((tag) => (
          <span key={tag} className="nova-tag">
            {tag === "grande_distribution"
              ? "grande distribution"
              : tag}
          </span>
        ))}
      </div>

      <h3 className="nova-signal-title">
        {signal.title}
      </h3>

      {signal.summary && (
        <p className="nova-signal-summary">
          {signal.summary}
        </p>
      )}

      {translation && (
        <p className="nova-signal-translated">
          <span className="nova-signal-translated-mark">
            fr
          </span>
          {translation}
        </p>
      )}

      {note && (
        <p className="nova-mode-help">{note}</p>
      )}

      {(signal.suppliers.length > 0 ||
        signal.houses.length > 0) && (
        <p className="nova-signal-mention">
          Concerne :{" "}
          {[...signal.suppliers, ...signal.houses].join(
            ", ",
          )}
        </p>
      )}

      <div className="nova-signal-actions">
        {signal.link && (
          <a
            href={signal.link}
            target="_blank"
            rel="noreferrer"
            className="nova-signal-link"
          >
            {signal.source}
          </a>
        )}

        {signal.translatable && !translation && (
          <button
            className="nova-ghost"
            onClick={translate}
            disabled={busy}
          >
            {busy ? "Traduction..." : "Traduire"}
          </button>
        )}
      </div>
    </article>
  );
}
