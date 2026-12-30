import { useState } from "react";
import { importFolder, reviewFolder, confirmFolderSelection, DOCUMENT_KINDS, type DocumentKind, type FolderReview, type ImportResult } from "../services/importsService";
const ACCEPTED = ".pdf,.xlsx,.xlsm,.xls,.csv,.docx,.pptx,.txt";
type Pending = { file: File; name: string; selected: boolean };
const isTauri = () => typeof window !== "undefined" && "__TAURI_INTERNALS__" in window;
export default function ImportView({ onImported }: { onImported?: () => void }) {
  const [pending, setPending] = useState<Pending[]>([]);
  const [review, setReview] = useState<FolderReview | null>(null);
  const [checked, setChecked] = useState<string[]>([]);
  const [decisions, setDecisions] = useState<Record<string, DocumentKind>>({});
  const [folder, setFolder] = useState("imports");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<ImportResult | null>(null);
  async function run(task: () => Promise<ImportResult>) {
    setLoading(true); setError("");
    try { const response = await task(); setResult(response); setPending([]); setReview(null); setChecked([]); setDecisions({}); onImported?.(); }
    catch (cause) { setError(cause instanceof Error ? cause.message : "Import impossible."); }
    finally { setLoading(false); }
  }
  function stage(files: File[], name: string) {
    setFolder(name); setReview(null); setResult(null); setError("");
    setPending(files.map(file => ({ file, name: (file as File & { webkitRelativePath?: string }).webkitRelativePath || file.name, selected: false })));
  }
  function pickFile() {
    const input = document.createElement("input"); input.type = "file"; input.accept = ACCEPTED; input.multiple = true;
    input.onchange = () => { if (input.files?.length) stage(Array.from(input.files), "imports"); }; input.click();
  }
  function pickFolder() {
    if (isTauri()) { void pickTauriFolder(); return; }
    const input = document.createElement("input"); input.type = "file"; input.setAttribute("webkitdirectory", ""); input.multiple = true;
    input.onchange = () => { if (!input.files?.length) return; const files = Array.from(input.files); const relative = (files[0] as File & { webkitRelativePath?: string }).webkitRelativePath || ""; stage(files, relative.split("/")[0] || "imports"); };
    input.click();
  }
  async function pickTauriFolder() {
    try {
      const dialog = await import("@tauri-apps/plugin-dialog");
      const selected = await dialog.open({ directory: true, multiple: false });
      if (typeof selected !== "string") return;
      setLoading(true); setError(""); setResult(null); setPending([]); setChecked([]);
      const data = await reviewFolder(selected);
      setReview(data);
      setDecisions(Object.fromEntries(data.documents.map(item => [item.name, DOCUMENT_KINDS.includes(item.kind) ? item.kind : "inconnu"])) as Record<string, DocumentKind>);
    } catch (cause) { setError(cause instanceof Error ? cause.message : "Prévisualisation impossible."); }
    finally { setLoading(false); }
  }
  const selectedBrowser = pending.filter(item => item.selected);
  return <div className="nova-import">
    <p className="nova-lead-text">Choisissez les documents à intégrer. Rien n'est présélectionné. Dans l'application Windows, corrigez les catégories proposées avant validation. Une catégorie ne constitue pas une preuve de vente.</p>
    <div className="nova-import-box"><div className="nova-import-actions">
      <button type="button" className="nova-primary" disabled={loading} onClick={pickFolder}>Choisir un dossier</button>
      <button type="button" className="nova-ghost" disabled={loading} onClick={pickFile}>Choisir des fichiers</button>
    </div></div>
    {pending.length > 0 && <section className="nova-import-result"><h3>Vérifier les fichiers ({selectedBrowser.length}/{pending.length})</h3>
      <p>Prévisualisation des noms uniquement dans le navigateur. L'analyse approfondie et la correction des catégories nécessitent encore un raccordement pour ce mode.</p>
      <div style={{ maxHeight: 340, overflowY: "auto" }}>{pending.map((item, index) => <label key={`${item.name}-${index}`} style={{ display: "flex", gap: 12, padding: 8 }}>
        <input type="checkbox" checked={item.selected} disabled={loading} onChange={() => setPending(current => current.map((entry, i) => i === index ? { ...entry, selected: !entry.selected } : entry))} />
        <span style={{ overflowWrap: "anywhere" }}>{item.name}</span></label>)}</div>
      <div className="nova-import-actions"><button type="button" className="nova-primary" disabled={loading || !selectedBrowser.length} onClick={() => void run(() => importFolder(selectedBrowser.map(item => item.file), folder))}>Importer la sélection</button>
        <button type="button" className="nova-ghost" disabled={loading} onClick={() => setPending([])}>Annuler</button></div></section>}
    {review && <section className="nova-import-result"><h3>Prévisualisation du dossier ({checked.length}/{review.count})</h3><p>{review.message}</p>
      <div style={{ maxHeight: 340, overflowY: "auto" }}>{review.documents.map(item => <div key={item.name} style={{ display: "flex", gap: 12, padding: 8, alignItems: "center", flexWrap: "wrap" }}>
        <label style={{ display: "flex", gap: 8, flex: "1 1 180px", overflowWrap: "anywhere" }}><input type="checkbox" checked={checked.includes(item.name)} disabled={loading} onChange={() => setChecked(current => current.includes(item.name) ? current.filter(name => name !== item.name) : [...current, item.name])} />{item.name}</label>
        <label>Catégorie <select value={decisions[item.name] || "inconnu"} disabled={loading} onChange={event => setDecisions(current => ({ ...current, [item.name]: event.target.value as DocumentKind }))}>
          {DOCUMENT_KINDS.map(kind => <option key={kind} value={kind}>{kind}</option>)}
        </select></label><small>{item.extraction_status || "non lu"}</small>
      </div>)}</div>
      <div className="nova-import-actions"><button type="button" className="nova-primary" disabled={loading || !checked.length} onClick={() => void run(() => confirmFolderSelection(review.folder, checked, Object.fromEntries(checked.map(name => [name, decisions[name] || "inconnu"])) as Record<string, DocumentKind>))}>Confirmer et importer {checked.length} document(s)</button>
        <button type="button" className="nova-ghost" disabled={loading} onClick={() => { setReview(null); setChecked([]); setDecisions({}); }}>Annuler</button></div></section>}
    {loading && <p role="status">Traitement en cours...</p>}
    {error && <div className="nova-empty" role="alert">{error}</div>}
    {result && <div className="nova-import-result" role="status">{result.documents_count} document(s) intégré(s). {result.routing_saved ? "Catégories enregistrées." : ""}</div>}
  </div>;
}
