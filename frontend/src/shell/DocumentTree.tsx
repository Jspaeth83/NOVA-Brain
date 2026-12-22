import { useEffect, useState } from "react";
import { apiDelete, apiGet, apiPost } from "../services/apiClient";
import { openPath } from "../services/filesService";

type Entry = { name: string; path: string; absolute_path: string; type: "folder" | "file" };
type Listing = { path: string; entries: Entry[] };
type Supplier = { name: string };
type Links = { links: Record<string, string[]> };

export default function DocumentTree() {
  const [path, setPath] = useState("");
  const [listing, setListing] = useState<Listing | null>(null);
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [supplier, setSupplier] = useState("");
  const [links, setLinks] = useState<Record<string, string[]>>({});
  const [error, setError] = useState("");
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState(false);
  async function refreshLinks() {
    const response = await apiGet<Links>("/suppliers/links");
    setLinks(response.links);
  }
  useEffect(() => {
    let active = true;
    apiGet<Supplier[]>("/suppliers").then((items) => { if (active) setSuppliers(items); }).catch(() => {});
    apiGet<Links>("/suppliers/links").then((items) => { if (active) setLinks(items.links); }).catch(() => {});
    return () => { active = false; };
  }, []);
  useEffect(() => {
    let active = true;
    setBusy(true);
    setError("");
    apiGet<Listing>(`/documents/tree?path=${encodeURIComponent(path)}`)
      .then((data) => { if (active) setListing(data); })
      .catch((e) => { if (active) { setListing(null); setError(e instanceof Error ? e.message : "Dossier inaccessible"); } })
      .finally(() => { if (active) setBusy(false); });
    return () => { active = false; };
  }, [path]);
  const parent = path.split("/").slice(0, -1).join("/");
  const linked = Object.entries(links).filter(([, folders]) => folders.includes(path)).map(([name]) => name);
  async function changeLink(remove: boolean, name: string) {
    if (!path || !name) return;
    setError("");
    try {
      if (remove) await apiDelete("/suppliers/links", { supplier: name, path });
      else await apiPost("/suppliers/links", { supplier: name, path });
      await refreshLinks();
      setNote(remove ? "Association supprimée." : "Association enregistrée.");
    } catch (e) { setError(e instanceof Error ? e.message : "Association impossible"); }
  }
  return (
    <section aria-label="Explorateur documentaire" style={{ padding: 16, border: "1px solid #64748b55", borderRadius: 12, marginTop: 20 }}>
      <h3>Bibliothèque documentaire</h3>
      <p style={{ opacity: 0.7 }}>Dossiers réels, sans reclassement automatique.</p>
      <div style={{ display: "flex", gap: 8, alignItems: "center", marginBottom: 12 }}>
        <button type="button" disabled={!path} onClick={() => setPath(parent)}>Retour</button>
        <span style={{ overflowWrap: "anywhere" }}>{path || "Documents"}</span>
      </div>
      {path && <div style={{ padding: 12, border: "1px solid #64748b55", borderRadius: 8, marginBottom: 12 }}>
        <label htmlFor="nova-link-supplier">Associer ce dossier à un fournisseur : </label>
        <select id="nova-link-supplier" value={supplier} onChange={(e) => setSupplier(e.target.value)}>
          <option value="">Choisir un fournisseur</option>
          {suppliers.map((item) => <option key={item.name} value={item.name}>{item.name}</option>)}
        </select>
        <button type="button" disabled={!supplier} onClick={() => void changeLink(false, supplier)}>Associer</button>
        {linked.map((name) => <div key={name} style={{ marginTop: 8 }}>{name} <button type="button" onClick={() => void changeLink(true, name)}>Retirer le lien</button></div>)}
      </div>}
      {busy && <p role="status">Lecture du dossier…</p>}
      {error && <p role="alert">{error}</p>}
      {note && <p role="status">{note}</p>}
      {!busy && listing?.entries.length === 0 && <p>Dossier vide.</p>}
      <ul style={{ listStyle: "none", padding: 0, display: "grid", gap: 8 }}>
        {listing?.entries.map((item) => (
          <li key={item.path}>
            <button type="button" style={{ textAlign: "left", width: "100%", padding: 10, borderRadius: 8 }}
              onClick={async () => {
                if (item.type === "folder") { setPath(item.path); setNote(""); return; }
                try {
                  const result = await openPath(item.absolute_path);
                  if (!result.success) setError(result.message || "Ouverture impossible");
                } catch (e) { setError(e instanceof Error ? e.message : "Ouverture impossible"); }
              }}>
              {item.type === "folder" ? "📁" : "📄"} {item.name}
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
