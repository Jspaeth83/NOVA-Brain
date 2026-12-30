import { useState } from "react";
import { importFolder, scanFolder, type ImportResult } from "../services/importsService";

function tauriAvailable(): boolean {
  return typeof window !== "undefined" && "__TAURI_INTERNALS__" in window;
}

const ACCEPTED = ".pdf,.xlsx,.xlsm,.xls,.csv,.docx,.pptx,.txt";
type Pending = { file: File; name: string; selected: boolean };

function suggestion(name: string): string {
  const text = name.toLocaleLowerCase("fr");
  if (/tarif|prix|catalogue/.test(text)) return "Tarifs / Produits";
  if (/devis|offre/.test(text)) return "Devis / Offres";
  if (/commande|\bcmd\b/.test(text)) return "Commandes";
  if (/facture|invoice/.test(text)) return "Factures";
  if (/livraison|bordereau/.test(text)) return "Livraisons";
  if (/vente|commission|budget/.test(text)) return "Budget / Ventes";
  return "À classer";
}

export default function ImportView({ onImported }: { onImported?: () => void }) {
  const [pending, setPending] = useState<Pending[]>([]);
  const [folder, setFolder] = useState("imports");
  const [selectedPath, setSelectedPath] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<ImportResult | null>(null);

  async function send(task: () => Promise<ImportResult>, label: string) {
    setLoading(true);
    setError("");
    try {
      const response = await task();
      setResult(response);
      setSelectedPath(label);
      setPending([]);
      onImported?.();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Import impossible.");
    } finally {
      setLoading(false);
    }
  }

  function stage(files: File[], name: string) {
    setFolder(name);
    setPending(files.map(file => ({
      file,
      name: (file as File & { webkitRelativePath?: string }).webkitRelativePath || file.name,
      selected: false,
    })));
    setResult(null);
    setError("");
  }

  function pickFile() {
    const input = document.createElement("input");
    input.type = "file";
    input.accept = ACCEPTED;
    input.multiple = true;
    input.onchange = () => {
      if (input.files?.length) stage(Array.from(input.files), "imports");
    };
    input.click();
  }

  function pickFolder() {
    if (tauriAvailable()) {
      void pickFolderTauri();
      return;
    }
    const input = document.createElement("input");
    input.type = "file";
    input.setAttribute("webkitdirectory", "");
    input.setAttribute("directory", "");
    input.multiple = true;
    input.onchange = () => {
      if (!input.files?.length) return;
      const files = Array.from(input.files);
      const relative = (files[0] as File & { webkitRelativePath?: string }).webkitRelativePath || "";
      stage(files, relative.split("/")[0] || "imports");
    };
    input.click();
  }

  async function pickFolderTauri() {
    try {
      const dialog = await import("@tauri-apps/plugin-dialog");
      const selected = await dialog.open({ directory: true, multiple: false });
      if (typeof selected !== "string") return;
      // The existing local scan endpoint imports the entire folder immediately.
      // Require explicit acknowledgement until a server-side preview endpoint exists.
      const accepted = window.confirm(`Importer tous les documents pris en charge depuis ce dossier ?\n${selected}\n\nLe classement sera effectué après l'import. Annuler pour ne rien importer.`);
      if (!accepted) return;
      await send(() => scanFolder(selected), selected);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Sélecteur indisponible.");
    }
  }

  const selected = pending.filter(item => item.selected);
  function confirmImport() {
    if (!selected.length || loading) return;
    void send(() => importFolder(selected.map(item => item.file), folder), `${selected.length} document(s)`);
  }

  return (
    <div className="nova-import">
      <p className="nova-lead-text">Sélectionnez vos documents. Dans le navigateur, vérifiez la liste et cochez uniquement ceux que vous souhaitez intégrer. Le classement affiché avant import est une suggestion basée sur le nom, pas une analyse du contenu.</p>
      <div className="nova-import-box">
        <span className="nova-import-path">{selectedPath || "Aucun import confirmé"}</span>
        <div className="nova-import-actions">
          <button type="button" className="nova-primary" onClick={pickFolder} disabled={loading}>Choisir un dossier</button>
          <button type="button" className="nova-ghost" onClick={pickFile} disabled={loading}>Choisir des fichiers</button>
        </div>
      </div>
      {pending.length > 0 && (
        <section className="nova-import-result" aria-label="Documents à importer">
          <h3>Vérifier la sélection ({selected.length}/{pending.length})</h3>
          <p>Les documents non cochés ne seront pas envoyés. Les destinations proposées doivent être confirmées par l'analyse après import.</p>
          <div style={{ maxHeight: 340, overflowY: "auto" }}>
            {pending.map((item, index) => (
              <label key={`${item.name}-${index}`} style={{ display: "flex", gap: 12, alignItems: "center", padding: "8px 0" }}>
                <input type="checkbox" checked={item.selected} disabled={loading} onChange={() => setPending(current => current.map((entry, i) => i === index ? { ...entry, selected: !entry.selected } : entry))} />
                <span style={{ overflowWrap: "anywhere" }}>{item.name} <small>({suggestion(item.name)})</small></span>
              </label>
            ))}
          </div>
          <div className="nova-import-actions">
            <button type="button" className="nova-primary" disabled={!selected.length || loading} onClick={confirmImport}>{loading ? "Import en cours..." : `Importer ${selected.length} document(s)`}</button>
            <button type="button" className="nova-ghost" disabled={loading} onClick={() => setPending([])}>Annuler</button>
          </div>
        </section>
      )}
      {error && <div className="nova-empty" role="alert">{error}</div>}
      {result && <div className="nova-import-result" role="status">
        <span>{result.documents_count} document(s) intégré(s){result.skipped_count ? `, ${result.skipped_count} ignoré(s)` : ""}.</span>
        {result.supplier && <span> Dossier : {result.supplier}</span>}
        {result.documents?.length ? <span> {result.documents.slice(0, 8).map(item => item.relative || item.name).join(" · ")}</span> : null}
      </div>}
    </div>
  );
}
