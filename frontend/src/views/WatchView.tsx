import { useEffect, useRef, useState } from "react";

import type { WatchResult, WatchSignal } from "../types/watch";

import { getWatch } from "../services/watchService";
import { getTranslateStatus, translateText } from "../services/translateService";

type TranslationJob = {
  key: string;
  text: string;
  sourceLang: string;
  resolve: (value: string) => void;
  reject: (reason: Error) => void;
};

const translationCache = new Map<string, Promise<string>>();
const translationQueue: TranslationJob[] = [];
let activeTranslations = 0;

function drainTranslationQueue() {
  while (activeTranslations < 1 && translationQueue.length > 0) {
    const job = translationQueue.shift();
    if (!job) return;
    activeTranslations += 1;
    translateText(job.text, job.sourceLang)
      .then((result) => {
        if (!result.success || !result.translated) {
          throw new Error(result.message || "Traduction indisponible.");
        }
        job.resolve(result.translated);
      })
      .catch((cause: unknown) => {
        translationCache.delete(job.key);
        job.reject(cause instanceof Error ? cause : new Error("Traduction impossible."));
      })
      .finally(() => {
        activeTranslations -= 1;
        drainTranslationQueue();
      });
  }
}

function autoTranslate(signal: WatchSignal): Promise<string> {
  const text = `${signal.title}. ${signal.summary}`;
  const key = `${signal.lang}\u0000${text}`;
  const cached = translationCache.get(key);
  if (cached) return cached;

  const promise = new Promise<string>((resolve, reject) => {
    translationQueue.push({
      key,
      text,
      sourceLang: signal.lang,
      resolve,
      reject,
    });
    drainTranslationQueue();
  });
  translationCache.set(key, promise);
  return promise;
}

export default function WatchView() {
  const [watch, setWatch] = useState<WatchResult | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [translationAvailable, setTranslationAvailable] = useState<boolean | null>(null);
  const [translationMessage, setTranslationMessage] = useState("");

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

  useEffect(() => {
    let active = true;
    getTranslateStatus()
      .then((status) => {
        if (!active) return;
        setTranslationAvailable(status.available);
        setTranslationMessage(status.message);
      })
      .catch((cause: unknown) => {
        if (!active) return;
        setTranslationAvailable(false);
        setTranslationMessage(
          cause instanceof Error ? cause.message : "État du moteur de traduction indisponible.",
        );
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

      <p className="nova-mode-help" role="status">
        {translationAvailable === null
          ? "Vérification de la traduction automatique…"
          : translationAvailable
            ? "Les articles non francophones sont traduits automatiquement à leur affichage. Le texte original reste visible."
            : `Traduction automatique indisponible : ${translationMessage}`}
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
              translationAvailable={translationAvailable === true}
            />
          ))}
        </section>
      )}

      {others.length > 0 && (
        <section className="nova-watch-group">
          <h2>Par rayon ({others.length})</h2>

          {others.map((signal) => (
            <Signal
              key={signal.rank}
              signal={signal}
              translationAvailable={translationAvailable === true}
            />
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
 * tels que la source les publie. La traduction automatique est un
 * confort reserve aux articles non francophones ; elle s'affiche
 * sous l'original, jamais a sa place.
 */

function Signal({
  signal,
  highlight,
  translationAvailable,
}: {
  signal: WatchSignal;
  highlight?: boolean;
  translationAvailable: boolean;
}) {
  const [translation, setTranslation] = useState("");
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState("");
  const articleRef = useRef<HTMLElement | null>(null);

  useEffect(() => {
    if (!translationAvailable || !signal.translatable || signal.lang === "fr") {
      return;
    }

    const article = articleRef.current;
    if (!article) return;

    let active = true;
    let started = false;
    const startTranslation = () => {
      if (started) return;
      started = true;
      setBusy(true);
      autoTranslate(signal)
        .then((translated) => {
          if (active) setTranslation(translated);
        })
        .catch((cause: unknown) => {
          if (active) {
            setNote(cause instanceof Error ? cause.message : "Traduction impossible.");
          }
        })
        .finally(() => {
          if (active) setBusy(false);
        });
    };

    if (!("IntersectionObserver" in window)) {
      startTranslation();
      return () => {
        active = false;
      };
    }

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          observer.disconnect();
          startTranslation();
        }
      },
      { rootMargin: "160px 0px" },
    );
    observer.observe(article);
    return () => {
      active = false;
      observer.disconnect();
    };
  }, [signal, translationAvailable]);

  const tags = signal.tags || [];

  return (
    <article
      ref={articleRef}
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

        {signal.translatable && !translation && !note && (
          <span className="nova-mode-help">
            {busy ? "Traduction automatique en cours…" : "Traduction automatique à l’affichage"}
          </span>
        )}
      </div>
    </article>
  );
}
