import { useEffect, useState } from "react";
import { apiGet } from "../services/apiClient";
import PdfReader from "./PdfReader";

type Document = { name: string; path: string; bytes: number };

export default function DocumentBrowser() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [selected, setSelected] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [reload, setReload] = useState(0);
  useEffect(() => {
    let active = true;
    apiGet<{ documents: Document[] }>("/documents/pdf/list")
      .then((response) => { if (active) { setDocuments(response.documents); setError(""); } })
      .catch(() => { if (active) setError("Liste des PDF indisponible."); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [reload]);
  return (
    <section aria-label="Bibliothèque PDF" style={{ display: "grid", gap: 12, marginTop: 20 }}>
      <header style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12 }}>
        <h2 className="nova-know-title">Documents PDF</h2>
        <button type="button" className="nova-ghost" onClick={() => { setLoading(true); setReload((n) => n + 1); }}>Actualiser</button>
      </header>
      {loading && <p role="status">Recherche des PDF importés…</p>}
      {error && <p role="alert">{error}</p>}
      {!loading && !error && documents.length === 0 && <p className="nova-empty">Aucun PDF importé dans l'espace NOVA.</p>}
      {documents.length > 0 && <label>Choisir un document
        <select value={selected} onChange={(event) => setSelected(event.target.value)} style={{ display: "block", width: "100%", maxWidth: 620, padding: 12, marginTop: 8, borderRadius: 8 }}>
          <option value="">Sélectionner un PDF</option>
          {documents.map((document) => <option key={document.path} value={document.path}>{document.name} ({document.path})</option>)}
        </select>
      </label>}
      {selected && <PdfReader path={selected} onClose={() => setSelected("")} />}
    </section>
  );
}
