import { useEffect, useState } from "react";
import { apiGet } from "../services/apiClient";
import { openPath } from "../services/filesService";

type Entry = { name: string; path: string; absolute_path: string; type: "folder" | "file" };
type Listing = { path: string; entries: Entry[] };

export default function DocumentTree() {
  const [path, setPath] = useState("");
  const [listing, setListing] = useState<Listing | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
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
  return (
    <section aria-label="Explorateur documentaire" style={{ padding: 16, border: "1px solid #64748b55", borderRadius: 12, marginTop: 20 }}>
      <h3>Bibliothèque documentaire</h3>
      <p style={{ opacity: 0.7 }}>Dossiers réels, sans reclassement automatique.</p>
      <div style={{ display: "flex", gap: 8, alignItems: "center", marginBottom: 12 }}>
        <button type="button" disabled={!path} onClick={() => setPath(parent)}>Retour</button>
        <span style={{ overflowWrap: "anywhere" }}>{path || "Documents"}</span>
      </div>
      {busy && <p role="status">Lecture du dossier…</p>}
      {error && <p role="alert">{error}</p>}
      {!busy && listing?.entries.length === 0 && <p>Dossier vide.</p>}
      <ul style={{ listStyle: "none", padding: 0, display: "grid", gap: 8 }}>
        {listing?.entries.map((item) => (
          <li key={item.path}>
            <button type="button" style={{ textAlign: "left", width: "100%", padding: 10, borderRadius: 8 }}
              onClick={async () => {
                if (item.type === "folder") { setPath(item.path); return; }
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
