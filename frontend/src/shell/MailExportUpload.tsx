import { useState } from "react";
import { API_URL } from "../services/apiClient";

type Props = { onImported?: () => void };

export default function MailExportUpload({ onImported }: Props) {
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function upload(file: File) {
    setBusy(true); setError(""); setMessage("");
    try {
      const body = new FormData();
      body.append("file", file);
      const response = await fetch(`${API_URL}/accounts/messages/upload`, { method: "POST", body });
      if (!response.ok) {
        const detail = await response.text();
        throw new Error(`Import impossible (${response.status}) : ${detail.slice(0, 160)}`);
      }
      setMessage(`${file.name} importé. Le briefing peut maintenant être actualisé.`);
      onImported?.();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Import impossible");
    } finally { setBusy(false); }
  }

  return <section className="nova-orders-section" aria-label="Importer des messages sans connexion" style={{ display: "grid", gap: 10 }}>
    <h2>Importer des messages sans compte Azure</h2>
    <p className="nova-mode-help">Choisissez un export .eml, .mbox ou .txt. Le fichier est copié dans la boîte documentaire de NOVA, puis analysé par les règles existantes. Aucun mot de passe nécessaire.</p>
    <label className="nova-ghost" style={{ display: "inline-block", width: "fit-content", padding: 12, cursor: busy ? "wait" : "pointer" }}>
      {busy ? "Import en cours…" : "Choisir un export de messages"}
      <input type="file" accept=".eml,.mbox,.txt" disabled={busy} style={{ position: "absolute", width: 1, height: 1, opacity: 0 }} onChange={(event) => { const file = event.target.files?.[0]; event.target.value = ""; if (file) void upload(file); }} />
    </label>
    {message && <p role="status">{message}</p>}
    {error && <p role="alert">{error}</p>}
  </section>;
}
