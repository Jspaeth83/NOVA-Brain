/*
 * Vue Tarifs.
 *
 * CE QU'ELLE MONTRE : les produits des catalogues fournisseurs,
 * groupes par univers — Bieres, Vins, Spiritueux, Sans alcool,
 * Soft — puis par fournisseur, puis par famille ("ENERGY DRINK",
 * un rayon, une region), puis par type.
 *
 * CHAQUE PRODUIT EST CLIQUABLE : le clic ouvre LE TARIF D'OU IL
 * VIENT, via /open. On retombe donc toujours sur le bon document,
 * celui qui porte ce produit.
 *
 * UN CHAMP MANQUANT VAUT "n/c" : la forme de chaque ligne est
 * identique, qu'il y ait un gencode ou non.
 */

import { useCallback, useEffect, useState } from "react";

import {
  getTarifs,
  type TarifCatalog,
  type TarifProduct,
} from "../services/tarifsService";

import { openPath } from "../services/filesService";

function formatePrice(value: number | string): string {
  if (typeof value === "number") {
    return `${value.toFixed(2).replace(".", ",")} Ð`;
  }

  return String(value);
}

function TarifsView() {
  const [catalog, setCatalog] = useState<TarifCatalog | null>(null);

  const [error, setError] = useState<string>("");

  const [loading, setLoading] = useState<boolean>(true);

  const [message, setMessage] = useState<string>("");

  const load = useCallback(() => {
    setLoading(true);

    getTarifs()
      .then((value) => {
        setCatalog(value);
        setError("");
      })
      .catch(() => {
        setCatalog(null);

        /*
         * LE MESSAGE DOIT DIRE LE VRAI DIAGNOSTIC.
         *
         * Quand un ancien backend tourne encore sur le port,
         * le serveur repond, mais sans la route /tarifs : il
         * faut alors ARRETER l'ancien processus et relancer,
         * pas demarrer un backend qui tourne deja. Et tant que
         * le sidecar n'est pas reconstruit, l'application
         * parle a l'ancien binaire.
         */
        setError(
          "Les tarifs ne repondent pas. Le backend " +
            "embarque est peut-etre encore l'ancien : " +
            "fermez NOVA, arretez nova-server, " +
            "reconstruisez le sidecar, puis relancez.",
        );
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function openProduct(product: TarifProduct) {
    const result = await openPath(product.document_path);

    setMessage(result.message);
  }

  function openDocument(path: string) {
    openPath(path).then((result) =>
      setMessage(result.message),
    );
  }

  if (loading) {
    return (
      <section className="nova-tarifs">
        <p className="nova-tarifs-state">
          Lecture des catalogues...
        </p>
      </section>
    );
  }

  if (error) {
    return (
      <section className="nova-tarifs">
        <p className="nova-tarifs-state">{error}</p>

        <button
          className="nova-tarifs-refresh"
          onClick={load}
        >
          Reessayer
        </button>
      </section>
    );
  }

  if (!catalog || catalog.products === 0) {
    return (
      <section className="nova-tarifs">
        <p className="nova-tarifs-state">
          Aucun tarif lisible pour le moment.
          L'onglet Import range vos catalogues, et
          cette liste se remplit au prochain passage.
        </p>

        {catalog &&
          catalog.documents_non_lus.length > 0 && (
            <div className="nova-tarifs-unread">
              <h3>Documents non lus</h3>

              {catalog.documents_non_lus.map((item) => (
                <button
                  key={item.path}
                  className="nova-tarifs-link"
                  onClick={() => openDocument(item.path)}
                >
                  {item.supplier} — {item.name}
                </button>
              ))}
            </div>
          )}
      </section>
    );
  }

  return (
    <section className="nova-tarifs">
      <header className="nova-tarifs-head">
        <h2>Tarifs</h2>

        <p className="nova-tarifs-summary">
          {catalog.products} produit(s) dans{" "}
          {catalog.universes.length} univers,
          depuis {catalog.documents.length} document(s).
        </p>

        <button
          className="nova-tarifs-refresh"
          onClick={load}
        >
          Relire les catalogues
        </button>
      </header>

      {message && (
        <p className="nova-tarifs-message">{message}</p>
      )}

      {catalog.universes.map((univers) => (
        <article
          key={univers.univers}
          className="nova-tarifs-univers"
        >
          <h3 className="nova-tarifs-univers-name">
            {univers.univers}
            <span className="nova-tarifs-count">
              {univers.count} produit(s)
            </span>
          </h3>

          {univers.suppliers.map((supplier) => (
            <div
              key={`${univers.univers}-${supplier.supplier}`}
              className="nova-tarifs-supplier"
            >
              <h4 className="nova-tarifs-supplier-name">
                {supplier.supplier}
                <span className="nova-tarifs-count">
                  {supplier.count} produit(s)
                </span>
              </h4>

              {supplier.families.map((family) => (
                <div
                  key={family.family}
                  className="nova-tarifs-family"
                >
                  <h5>{family.family}</h5>

                  {family.types.map((type) => (
                    <div
                      key={type.color}
                      className="nova-tarifs-color"
                    >
                      <h6>{type.color}</h6>

                      <ul className="nova-tarifs-wines">
                        {type.products.map((product) => (
                          <li
                            key={`${product.document_path}-${product.name}`}
                          >
                            <button
                              className="nova-tarifs-wine"
                              onClick={() => openProduct(product)}
                              title={`Ouvrir ${product.document}`}
                            >
                              <span className="nova-tarifs-wine-name">
                                {product.name}
                              </span>

                              <span className="nova-tarifs-wine-meta">
                                {product.reference}
                              </span>

                              <span className="nova-tarifs-wine-price">
                                {formatePrice(product.price)}
                              </span>

                              <span className="nova-tarifs-wine-detail">
                                {product.contenance} · {product.gencode} ·{" "}
                                {product.packaging} · {product.degree}
                              </span>

                              <span className="nova-tarifs-wine-source">
                                {product.document}
                              </span>
                            </button>
                          </li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              ))}
            </div>
          ))}
        </article>
      ))}

      {catalog.documents_non_lus.length > 0 && (
        <article className="nova-tarifs-unread">
          <h3>Documents non lus</h3>

          <p className="nova-tarifs-unread-note">
            Ces documents n'ont pas de tableau de produits
            lisible par NOVA — les tarifs PDF en font
            partie, leurs colonnes n'existant pas dans le
            fichier. Ouvrez-les depuis leur lien : rien
            n'est devine, donc rien n'est faux.
          </p>

          {catalog.documents_non_lus.map((item) => (
            <button
              key={item.path}
              className="nova-tarifs-link"
              onClick={() => openDocument(item.path)}
            >
              {item.supplier} — {item.name}
            </button>
          ))}
        </article>
      )}
    </section>
  );
}

export default TarifsView;
