import { useEffect, useState } from "react";
import { API_URL } from "../services/apiClient";
import { beginLoading } from "../services/loadingTracker";

type PageResult = { document: string; page: number; pages: number; text: string; has_text: boolean; needs_ocr: boolean; method: string; ocr_status: string; tables: string[][][] };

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
    const finish = beginLoading("Analyse du PDF, page " + page);
    setLoading(true); setError(""); setResult(null);
    fetch(`${API_URL}/documents/pdf/text?path=${encoded}&page=${page}`, { signal: controller.signal })
      .then(async (response) => { if (!response.ok) throw new Error(`Lecture impossible (${response.status})`); return response.json() as Promise<PageResult>; })
      .then((data) => { if (!controller.signal.aborted) setResult(data); })
      .catch((reason: unknown) => { if (!controller.signal.aborted) setError(reason instanceof Error ? reason.message : "Lecture impossible"); })
      .finally(() => { finish(); if (!controller.signal.aborted) setLoading(false); });
    return () => { controller.abort(); finish(); };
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
      <section aria-label="Contenu extrait" style={{ padding: 16, border: "1px solid #94a3b855", borderRadius: 12 }}>
        <h3>Extraction, page {page}</h3>
        {loading && <p role="status">Analyse de la page…</p>}
        {error && <p role="alert">{error}</p>}
        {result && <p className="nova-mode-help">Méthode : {result.method === "ocr" ? "OCR" : result.method === "text" ? "Texte natif" : "Aucune extraction"}. Source : {result.document}, page {result.page}.</p>}
        {result?.needs_ocr && <p role="status">Texte non reconnu. Statut OCR : {result.ocr_status}. Vérifiez l'installation de Tesseract et des langues françaises et anglaises.</p>}
        {result?.has_text && <pre style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere", maxHeight: 320, overflowY: "auto", fontFamily: "inherit" }}>{result.text}</pre>}
        {result?.tables.map((table, tableIndex) => <div key={tableIndex} style={{ overflowX: "auto", marginTop: 16 }}>
          <h4>Tableau {tableIndex + 1}, page {result.page}</h4>
          <table style={{ borderCollapse: "collapse", width: "100%" }}><tbody>{table.map((row, rowIndex) => <tr key={rowIndex}>{row.map((cell, cellIndex) => <td key={cellIndex} style={{ border: "1px solid #94a3b855", padding: 8 }}>{cell}</td>)}</tr>)}</tbody></table>
        </div>)}
      </section>
    </section>
  );
}
