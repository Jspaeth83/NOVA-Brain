import { useEffect, useState } from "react";
import { API_URL, apiGet, apiPost } from "../services/apiClient";

type Profile = { id: string; provider: string; identifier: string; remember: boolean; connected: boolean; status: string };
const providers = ["outlook", "gmail", "imap", "linkedin", "facebook", "instagram"];

export default function ConnectedProfiles() {
  const [items, setItems] = useState<Profile[]>([]);
  const [provider, setProvider] = useState("outlook");
  const [identifier, setIdentifier] = useState("");
  const [remember, setRemember] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function refresh() {
    const response = await apiGet<{ profiles: Profile[] }>("/accounts/profiles");
    setItems(response.profiles);
  }
  useEffect(() => { void refresh().catch((e) => setError(e instanceof Error ? e.message : "Profils indisponibles")); }, []);
  async function add() {
    if (!identifier.trim()) { setError("Indiquez un identifiant."); return; }
    setBusy(true); setError("");
    try {
      await apiPost("/accounts/profiles", { provider, identifier: identifier.trim(), remember });
      setIdentifier(""); await refresh();
    } catch (e) { setError(e instanceof Error ? e.message : "Enregistrement impossible"); }
    finally { setBusy(false); }
  }
  async function remove(id: string) {
    setBusy(true); setError("");
    try {
      const response = await fetch(`${API_URL}/accounts/profiles/${encodeURIComponent(id)}`, { method: "DELETE" });
      if (!response.ok) throw new Error(`Suppression impossible (${response.status})`);
      await refresh();
    } catch (e) { setError(e instanceof Error ? e.message : "Suppression impossible"); }
    finally { setBusy(false); }
  }
  return <section className="nova-orders-section" aria-label="Comptes enregistrés">
    <h2>Mes comptes et réseaux sociaux</h2>
    <p className="nova-mode-help">Enregistrez vos comptes sans transmettre de mot de passe. La connexion et la synchronisation nécessitent encore un connecteur autorisé.</p>
    <div className="nova-import-actions" style={{ flexWrap: "wrap" }}>
      <label>Service <select value={provider} onChange={(e) => setProvider(e.target.value)}>{providers.map((p) => <option key={p} value={p}>{p}</option>)}</select></label>
      <label>Identifiant <input value={identifier} onChange={(e) => setIdentifier(e.target.value)} placeholder="Adresse ou nom de compte" /></label>
      <label><input type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)} /> Mémoriser le profil</label>
      <button type="button" disabled={busy} onClick={() => void add()}>Enregistrer</button>
    </div>
    {error && <p role="alert">{error}</p>}
    {items.length === 0 && <p>Aucun compte enregistré.</p>}
    {items.map((item) => <div key={item.id} className="nova-signal">
      <strong>{item.provider} : {item.identifier}</strong> <span className="nova-mode-help">{item.status}</span>
      <button type="button" disabled={busy} onClick={() => void remove(item.id)}>Supprimer</button>
    </div>)}
  </section>;
}
