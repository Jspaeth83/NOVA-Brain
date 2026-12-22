import { useEffect, useMemo, useState } from "react";
import type { ChangeEvent } from "react";
import { apiGet } from "../services/apiClient";
import PdfReader from "./PdfReader";

type Document = { name: string; path: string; bytes: number };
const RECENTS_KEY = "nova.pdf.recent.paths";

function getRecents(): string[] {
  try {
    const value: unknown = JSON.parse(localStorage.getItem(RECENTS_KEY) || "[]");
    return Array.isArray(value) ? value.filter((item): item is string => typeof item === "string").slice(0, 8) : [];
  } catch { return []; }
}

export default function DocumentBrowser() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [selected, setSelected] = useState("");
  const [query, setQuery] = useState("");
  const [recents, setRecents] = useState<string[]>(getRecents);
  const [localFile, setLocalFile] = useState<File | null>(null);
  const [localUrl, setLocalUrl] = useState("");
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

  useEffect(() => {
    if (!localFile) { setLocalUrl(""); return; }
    const url = URL.createObjectURL(localFile);
    setLocalUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [localFile]);

  const filtered = useMemo(() => {
    const term = query.trim().toLocaleLowerCase();
    return documents.filter((doc) => `${doc.name} ${doc.path}`.toLocaleLowerCase().includes(term));
  }, [documents, query]);

  function openDocument(path: string) {
    setSelected(path);
    setLocalFile(null);
    const next = [path, ...recents.filter((item) => item !== path)].slice(0, 8);
    setRecents(next);
    try { localStorage.setItem(RECENTS_KEY, JSON.stringify(next)); } catch { /* optional browser storage */ }
  }

  function chooseLocal(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    if (!file.name.toLowerCase().endsWith(".pdf")) { setError("Choisissez un fichier PDF."); return; }
    setError("");
    setSelected("");
    setLocalFile(file);
  }

  const recentDocuments = recents.map((path) => documents.find((doc) => doc.path === path)).filter((doc): doc is Document => Boolean(doc));
  return (
    <section aria-label="Bibliothèque PDF" style={{ display: "grid", gap: 14, marginTop: 20 }}>
      <header style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12, flexWrap: "wrap" }}>
        <h2 className="nova-know-title">Documents PDF</h2>
        <button type="button" className="nova-ghost" onClick={() => { setLoading(true); setReload((n) => n + 1); }}>Actualiser</button>
      </header>
      <div style={{ display: "flex", gap: 10, flexWrap: "wrap", alignItems: "end" }}>
        <label style={{ flex: "1 1 260px", minWidth: 0 }}>Rechercher un document
          <input type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Nom, fournisseur, dossier…" style={{ display: "block", width: "100%", padding: 11, marginTop: 7, borderRadius: 9, background: "#101d2b", color: "#e5f3ff", border: "1px solid #4b718d" }} />
        </label>
        <label className="nova-ghost" style={{ padding: 11, cursor: "pointer", borderRadius: 9 }}>Parcourir mon ordinateur
          <input type="file" accept=".pdf,application/pdf" onChange={chooseLocal} style={{ position: "absolute", width: 1, height: 1, opacity: 0 }} />
        </label>
      </div>
      {loading && <p role="status">Recherche des PDF importés…</p>}
      {error && <p role="alert">{error}</p>}
      {!loading && !error && documents.length === 0 && <p className="nova-empty">Aucun PDF importé dans l'espace NOVA.</p>}
      {recentDocuments.length > 0 && <div><strong>Récemment consultés</strong><div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginTop: 8 }}>{recentDocuments.map((doc) => <button type="button" className="nova-ghost" key={doc.path} onClick={() => openDocument(doc.path)}>{doc.name}</button>)}</div></div>}
      {documents.length > 0 && <div aria-label="Résultats de recherche PDF"><small>{filtered.length} document(s)</small>
        <div style={{ maxHeight: 260, overflowY: "auto", border: "1px solid #35516a", borderRadius: 10, marginTop: 7 }}>
          {filtered.slice(0, 200).map((doc) => <button type="button" key={doc.path} onClick={() => openDocument(doc.path)} aria-pressed={selected === doc.path} style={{ display: "grid", gap: 3, textAlign: "left", width: "100%", padding: "10px 12px", border: 0, borderBottom: "1px solid #35516a55", background: selected === doc.path ? "#16445b" : "transparent", color: "#e5f3ff", cursor: "pointer" }}><strong>{doc.name}</strong><small style={{ opacity: .75, overflowWrap: "anywhere" }}>{doc.path}</small></button>)}
          {filtered.length === 0 && <p style={{ padding: 12 }}>Aucun document correspondant.</p>}
          {filtered.length > 200 && <p style={{ padding: 12 }}>Affichage limité à 200 résultats. Précisez votre recherche.</p>}
        </div>
      </div>}
      {localUrl && <section aria-label="Aperçu PDF local" style={{ display: "grid", gap: 10 }}><header style={{ display: "flex", justifyContent: "space-between" }}><strong>{localFile?.name} (consultation locale, sans import)</strong><button type="button" className="nova-ghost" onClick={() => setLocalFile(null)}>Fermer</button></header><object data={localUrl} type="application/pdf" aria-label="PDF local" style={{ width: "100%", minHeight: 500, borderRadius: 12 }}><a href={localUrl} target="_blank" rel="noreferrer">Ouvrir le PDF local</a></object><p>Ce fichier reste local : aucune extraction ni import automatique.</p></section>}
      {selected && <PdfReader path={selected} onClose={() => setSelected("")} />}
    </section>
  );
}
