import { useEffect, useState } from "react";
import { API_URL } from "../services/apiClient";

type PageResult = { document: string; page: number; pages: number; text: string; has_text: boolean; needs_ocr: boolean };

/** Shared reader: pass a workspace-relative or workspace-absolute PDF path. */
export default function PdfReader({ path, onClose }: { path: string; onClose?: () => void }) {
  const [page, setPage] = useState(1);
  const [result, setResult] = useState<PageResult | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const encoded = encodeURIComponent(path);
  const url = `${API_URL}/documents/pdf/view?path=${encoded}`;

  useEffect(() => { setPage(1); }, [path]);
  useEffect(() => {
    if (!path) return;
    const controller = new AbortController();
    setLoading(true);
    setError("");
    setResult(null);
    fetch(`${API_URL}/documents/pdf/text?path=${encoded}&page=${page}`, { signal: controller.signal })
      .then(async (response) => { if (!response.ok) throw new Error(`Lecture impossible (${response.status})`); return response.json() as Promise<PageResult>; })
      .then(setResult)
      .catch((reason: unknown) => { if (!controller.signal.aborted) setError(reason instanceof Error ? reason.message : "Lecture impossible"); })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [encoded, page, path]);

  if (!path) return <p className="nova-empty">Sélectionnez un document PDF.</p>;
  return (
    <section aria-label="Lecteur PDF NOVA" style={{ display: "grid", gap: 12 }}>
      <header style={{ display: "flex", gap: 12, alignItems: "center", flexWrap: "wrap" }}>
        <strong>Lecteur PDF</strong>
        <button type="button" className="nova-ghost" disabled={page <= 1} onClick={() => setPage((p) => Math.max(1, p - 1))}>Précédente</button>
        <span aria-live="polite">Page {page}{result ? ` / ${result.pages}` : ""}</span>
        <button type="button" className="nova-ghost" disabled={!result || page >= result.pages} onClick={() => setPage((p) => p + 1)}>Suivante</button>
        {onClose && <button type="button" className="nova-ghost" onClick={onClose}>Fermer</button>}
      </header>
      <object data={`${url}#page=${page}`} type="application/pdf" aria-label="Document PDF original" style={{ width: "100%", minHeight: 440, border: "1px solid #94a3b855", borderRadius: 12 }}>
        <p>Aperçu PDF indisponible. <a href={url} target="_blank" rel="noreferrer">Ouvrir le PDF</a></p>
      </object>
      <section aria-label="Texte extrait" style={{ padding: 16, border: "1px solid #94a3b855", borderRadius: 12 }}>
        <h3>Texte extrait, page {page}</h3>
        {loading && <p role="status">Analyse de la page…</p>}
        {error && <p role="alert">{error}</p>}
        {result?.needs_ocr && <p role="status">Aucun texte extractible : document probablement scanné. Une reconnaissance OCR est nécessaire.</p>}
        {result?.has_text && <pre style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere", maxHeight: 320, overflowY: "auto", fontFamily: "inherit" }}>{result.text}</pre>}
      </section>
    </section>
  );
}
