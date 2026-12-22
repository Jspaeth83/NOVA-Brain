import { useEffect, useState } from "react";
import { API_URL, apiGet, apiPost } from "../services/apiClient";

type Profile = { id: string; provider: string; identifier: string; remember: boolean; connected: boolean; status: string };
type Connector = { provider: string; authentication: string; application_configured: boolean; connected: boolean; synchronization_available: boolean; status: string };
const providers = ["outlook", "gmail", "imap", "linkedin", "facebook", "instagram"];
const fieldStyle = { display: "block", width: "100%", minWidth: 0, padding: "11px 12px", borderRadius: 9, background: "#102032", color: "#e5f3ff", border: "1px solid #42647e", marginTop: 7 };

export default function ConnectedProfiles() {
  const [items, setItems] = useState<Profile[]>([]);
  const [connectors, setConnectors] = useState<Connector[]>([]);
  const [provider, setProvider] = useState("outlook");
  const [identifier, setIdentifier] = useState("");
  const [remember, setRemember] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
  const duplicate = items.some((item) => item.provider === provider && item.identifier.trim().toLocaleLowerCase() === identifier.trim().toLocaleLowerCase());
  async function refresh() {
    const [profiles, available] = await Promise.all([
      apiGet<{ profiles: Profile[] }>("/accounts/profiles"),
      apiGet<{ providers: Connector[] }>("/accounts/connectors"),
    ]);
    setItems(profiles.profiles);
    setConnectors(available.providers);
  }
  useEffect(() => { void refresh().catch((e) => setError(e instanceof Error ? e.message : "Profils indisponibles")); }, []);
  async function add() {
    if (!identifier.trim()) { setError("Indiquez un identifiant."); return; }
    if (duplicate) { setError(""); setNotice("Ce profil est déjà enregistré. Il n'est pas encore connecté à la messagerie."); return; }
    setBusy(true); setError(""); setNotice("");
    try {
      await apiPost("/accounts/profiles", { provider, identifier: identifier.trim(), remember });
      setIdentifier(""); await refresh();
      setNotice("Profil enregistré. La connexion nécessite encore une autorisation auprès du service.");
    } catch (e) {
      const message = e instanceof Error ? e.message : "Enregistrement impossible";
      if (message.includes("409")) { await refresh().catch(() => undefined); setNotice("Ce profil est déjà enregistré. Aucune nouvelle connexion n'a été créée."); }
      else setError(message);
    } finally { setBusy(false); }
  }
  async function remove(id: string) {
    setBusy(true); setError(""); setNotice("");
    try {
      const response = await fetch(`${API_URL}/accounts/profiles/${encodeURIComponent(id)}`, { method: "DELETE" });
      if (!response.ok) throw new Error(`Suppression impossible (${response.status})`);
      await refresh();
      setNotice("Profil supprimé.");
    } catch (e) { setError(e instanceof Error ? e.message : "Suppression impossible"); }
    finally { setBusy(false); }
  }
  return <section className="nova-orders-section" aria-label="Comptes enregistrés" style={{ display: "grid", gap: 18 }}>
    <div><h2>Mes comptes et réseaux sociaux</h2><p className="nova-mode-help">Enregistrez un profil, sans mot de passe. Un profil enregistré n'est pas une connexion active. Pour analyser des messages sans OAuth, utilisez l'importation d'exports plus bas.</p></div>
    <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: 14, padding: 18, border: "1px solid #34526c", borderRadius: 14, background: "#0c1928" }}>
      <label style={{ minWidth: 0 }}>Service<select style={fieldStyle} value={provider} onChange={(e) => { setProvider(e.target.value); setError(""); setNotice(""); }}>{providers.map((p) => <option key={p} value={p}>{p}</option>)}</select></label>
      <label style={{ minWidth: 0 }}>Adresse ou identifiant<input style={fieldStyle} value={identifier} onChange={(e) => { setIdentifier(e.target.value); setError(""); setNotice(""); }} placeholder="Adresse ou nom de compte" autoComplete="username" /></label>
      <label style={{ display: "flex", alignItems: "center", gap: 10, alignSelf: "center" }}><input type="checkbox" checked={remember} onChange={(e) => setRemember(e.target.checked)} /> Mémoriser ce profil</label>
      <button className="nova-ghost" type="button" style={{ alignSelf: "center", padding: 12 }} disabled={busy || !identifier.trim() || duplicate} onClick={() => void add()}>{duplicate ? "Déjà enregistré" : busy ? "Traitement…" : "Enregistrer le profil"}</button>
    </div>
    {duplicate && <p role="status" className="nova-mode-help">Ce compte existe déjà dans NOVA. Il n'est pas nécessaire de l'enregistrer une seconde fois.</p>}
    {error && <p role="alert" style={{ color: "#ffb4a8" }}>{error}</p>}
    {notice && <p role="status">{notice}</p>}
    <div style={{ display: "grid", gap: 10 }}>
      <h3>Profils enregistrés</h3>
      {items.length === 0 && <p className="nova-mode-help">Aucun compte enregistré.</p>}
      {items.map((item) => <div key={item.id} className="nova-signal" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
        <div><strong>{item.provider} : {item.identifier}</strong><p className="nova-mode-help">{item.connected ? "Connecté" : "Profil enregistré, non connecté"} · {item.status}</p></div>
        <button type="button" className="nova-ghost" disabled={busy} onClick={() => void remove(item.id)}>Supprimer</button>
      </div>)}
    </div>
    <div style={{ display: "grid", gap: 8 }}><h3>Disponibilité des connexions</h3>
      {connectors.map((item) => <div key={item.provider} style={{ display: "flex", justifyContent: "space-between", gap: 12, padding: 10, borderBottom: "1px solid #34526c", flexWrap: "wrap" }}><strong>{item.provider}</strong><span className="nova-mode-help">{item.status}</span></div>)}
      <p className="nova-mode-help">Les connexions OAuth et la synchronisation directe nécessitent une application autorisée. Aucun compte n'est synchronisé tant que cette étape n'est pas terminée.</p>
    </div>
  </section>;
}
