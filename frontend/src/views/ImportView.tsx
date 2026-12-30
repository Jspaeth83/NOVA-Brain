import { useState } from "react";
import { importFolder, reviewFolder, confirmFolderSelection, type FolderReview, type ImportResult } from "../services/importsService";

const ACCEPTED = ".pdf,.xlsx,.xlsm,.xls,.csv,.docx,.pptx,.txt";
type Pending = { file: File; name: string; selected: boolean };
function isTauri(): boolean { return typeof window !== "undefined" && "__TAURI_INTERNALS__" in window; }
function suggestion(name: string): string {
  const text = name.toLocaleLowerCase("fr");
  if (/tarif|prix|catalogue/.test(text)) return "Tarifs / Produits";
  if (/devis|offre/.test(text)) return "Devis / Offres";
  if (/commande/.test(text)) return "Commandes";
  if (/facture|invoice/.test(text)) return "Factures";
  if (/livraison|bordereau/.test(text)) return "Livraisons";
  if (/vente|commission|budget/.test(text)) return "Budget / Ventes";
  return "À classer";
}
export default function ImportView({ onImported }: { onImported?: () => void }) {
  const [pending, setPending] = useState<Pending[]>([]);
  const [review, setReview] = useState<FolderReview | null>(null);
  const [checked, setChecked] = useState<string[]>([]);
  const [folder, setFolder] = useState("imports");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<ImportResult | null>(null);
  async function run(task: () => Promise<ImportResult>) {
    setLoading(true); setError("");
    try { const response = await task(); setResult(response); setPending([]); setReview(null); setChecked([]); onImported?.(); }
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
    } catch (cause) { setError(cause instanceof Error ? cause.message : "Prévisualisation impossible."); }
    finally { setLoading(false); }
  }
  const selectedBrowser = pending.filter(item => item.selected);
  return <div className="nova-import">
    <p className="nova-lead-text">Choisissez les documents à intégrer. Rien n'est présélectionné. Le classement avant import est indicatif et doit être confirmé par l'analyse documentaire.</p>
    <div className="nova-import-box"><div className="nova-import-actions">
      <button type="button" className="nova-primary" disabled={loading} onClick={pickFolder}>Choisir un dossier</button>
      <button type="button" className="nova-ghost" disabled={loading} onClick={pickFile}>Choisir des fichiers</button>
    </div></div>
    {pending.length > 0 && <section className="nova-import-result"><h3>Vérifier les fichiers ({selectedBrowser.length}/{pending.length})</h3>
      <div style={{ maxHeight: 340, overflowY: "auto" }}>{pending.map((item, index) => <label key={`${item.name}-${index}`} style={{ display: "flex", gap: 12, padding: 8 }}>
        <input type="checkbox" checked={item.selected} disabled={loading} onChange={() => setPending(current => current.map((entry, i) => i === index ? { ...entry, selected: !entry.selected } : entry))} />
        <span style={{ overflowWrap: "anywhere" }}>{item.name} <small>({suggestion(item.name)})</small></span></label>)}</div>
      <div className="nova-import-actions"><button type="button" className="nova-primary" disabled={loading || !selectedBrowser.length} onClick={() => void run(() => importFolder(selectedBrowser.map(item => item.file), folder))}>Importer la sélection</button>
        <button type="button" className="nova-ghost" disabled={loading} onClick={() => setPending([])}>Annuler</button></div></section>}
    {review && <section className="nova-import-result"><h3>Prévisualisation du dossier ({checked.length}/{review.count})</h3><p>{review.message}</p>
      <div style={{ maxHeight: 340, overflowY: "auto" }}>{review.documents.map(item => <label key={item.name} style={{ display: "flex", gap: 12, padding: 8 }}>
        <input type="checkbox" checked={checked.includes(item.name)} disabled={loading} onChange={() => setChecked(current => current.includes(item.name) ? current.filter(name => name !== item.name) : [...current, item.name])} />
        <span style={{ overflowWrap: "anywhere" }}>{item.name} <small>({item.suggested_tab}{item.requires_review ? ", à vérifier" : ""})</small></span></label>)}</div>
      <div className="nova-import-actions"><button type="button" className="nova-primary" disabled={loading || !checked.length} onClick={() => void run(() => confirmFolderSelection(review.folder, checked))}>Importer {checked.length} document(s)</button>
        <button type="button" className="nova-ghost" disabled={loading} onClick={() => { setReview(null); setChecked([]); }}>Annuler</button></div></section>}
    {loading && <p role="status">Traitement en cours...</p>}
    {error && <div className="nova-empty" role="alert">{error}</div>}
    {result && <div className="nova-import-result" role="status">{result.documents_count} document(s) intégré(s). {result.skipped_count ? `${result.skipped_count} ignoré(s).` : ""}</div>}
  </div>;
}
