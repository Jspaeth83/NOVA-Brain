import { useEffect, useMemo, useState } from "react";
import { apiGet } from "../services/apiClient";

type Tariff = { supplier: string; product: string; ean13?: string; price: number; currency?: string; status?: string };

export default function TariffsView() {
  const [items, setItems] = useState<Tariff[]>([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [reload, setReload] = useState(0);

  useEffect(() => {
    let active = true;
    apiGet<Tariff[]>("/offers")
      .then((data) => { if (active) { if (!Array.isArray(data)) throw new Error("Format de réponse invalide"); setItems(data); setError(""); } })
      .catch(() => { if (active) setError("Impossible de charger les tarifs depuis NOVA."); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [reload]);

  const filtered = useMemo(() => {
    const needle = query.trim().toLocaleLowerCase("fr-FR");
    return items.filter((item) => [item.product, item.supplier, item.ean13 ?? ""].some((value) => value.toLocaleLowerCase("fr-FR").includes(needle)));
  }, [items, query]);

  return (
    <section className="nova-center" aria-label="Catalogue tarifaire">
      <header className="nova-know-head"><div><h2 className="nova-know-title">Tarifs</h2><p className="nova-mode-help">Prix détectés dans les documents importés. Vérifiez toujours le document source avant une commande.</p></div>
        <button type="button" className="nova-ghost" onClick={() => { setLoading(true); setReload((n) => n + 1); }}>Actualiser</button>
      </header>
      <label htmlFor="tariffs-search">Rechercher un produit, fournisseur ou EAN</label>
      <input id="tariffs-search" type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Nom, fournisseur ou EAN" style={{ display: "block", width: "100%", maxWidth: 520, padding: 12, margin: "12px 0 20px", borderRadius: 10, border: "1px solid #94a3b8", background: "transparent", color: "inherit" }} />
      {loading && <p role="status">Chargement des tarifs…</p>}
      {error && <p role="alert">{error}</p>}
      {!loading && !error && filtered.length === 0 && <p className="nova-empty">Aucun tarif correspondant. Importez un catalogue ou modifiez votre recherche.</p>}
      {!loading && !error && filtered.length > 0 && (
        <div style={{ overflowX: "auto" }}><table style={{ width: "100%", borderCollapse: "collapse", textAlign: "left" }}>
          <thead><tr><th scope="col">Produit</th><th scope="col">Fournisseur</th><th scope="col">EAN</th><th scope="col">Prix détecté</th></tr></thead>
          <tbody>{filtered.map((item, index) => <tr key={`${item.ean13 ?? item.product}-${item.supplier}-${index}`}>
            <td style={{ padding: 12, borderBottom: "1px solid #94a3b855" }}>{item.product}</td><td>{item.supplier || "Non identifié"}</td><td>{item.ean13 || "—"}</td>
            <td>{Number.isFinite(item.price) ? item.price.toLocaleString("fr-FR", { style: "currency", currency: "EUR" }) : "À vérifier"}</td>
          </tr>)}</tbody>
        </table></div>
      )}
    </section>
  );
}
