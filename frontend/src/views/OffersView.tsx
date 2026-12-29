import { useEffect, useState } from "react";

import { getQuoteDocuments } from "../services/classifiedDocumentsService";
import { openPath } from "../services/filesService";
import type { ClassifiedDocument } from "../types/classifiedDocument";

export default function OffersView() {
  const [documents, setDocuments] = useState<ClassifiedDocument[]>([]);
  const [error, setError] = useState("");
  const [note, setNote] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;

    getQuoteDocuments()
      .then((result) => {
        if (active) {
          setDocuments(result.documents);
          setError("");
        }
      })
      .catch((cause) => {
        if (active) {
          setError(
            cause instanceof Error
              ? cause.message
              : "Les devis sont indisponibles.",
          );
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  async function open(path: string, reveal = false) {
    const result = await openPath(path, reveal);
    setNote(result.message);
  }

  if (loading) {
    return <div className="nova-empty">Recherche des devis...</div>;
  }

  if (error) {
    return <div className="nova-empty">{error}</div>;
  }

  return (
    <div className="nova-orders">
      {note && <div className="nova-status">{note}</div>}
      <section className="nova-orders-section">
        <h2>Devis détectés ({documents.length})</h2>
        <p className="nova-mode-help">
          Documents identifiés par l’analyse documentaire. Les originaux restent
          à leur emplacement dans Documents.
        </p>
        {documents.length === 0 ? (
          <div className="nova-empty">
            Aucun devis détecté dans les documents analysés.
          </div>
        ) : (
          documents.map((document) => (
            <article key={document.path} className="nova-signal">
              <div className="nova-signal-meta">
                <span className="nova-signal-source">Devis</span>
                <span>{document.relative_path || document.name}</span>
              </div>
              <h3 className="nova-signal-title">{document.name}</h3>
              <p className="nova-signal-summary">
                Classement selon : {document.classification_source}
              </p>
              <div className="nova-signal-actions">
                <button
                  type="button"
                  className="nova-primary"
                  onClick={() => open(document.path)}
                >
                  Ouvrir le devis
                </button>
                <button
                  type="button"
                  className="nova-ghost"
                  onClick={() => open(document.path, true)}
                >
                  Afficher dans le dossier
                </button>
              </div>
            </article>
          ))
        )}
      </section>
    </div>
  );
}
