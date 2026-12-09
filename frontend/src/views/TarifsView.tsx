/*
 * Vue Tarifs.
 *
 * CE QU'ELLE MONTRE : les produits des catalogues fournisseurs,
 * groupes par univers — Bieres, Vins, Spiritueux, Sans alcool,
 * Soft — puis par fournisseur, puis par famille, puis par type.
 *
 * CHAQUE PRODUIT EST CLIQUABLE : le clic ouvre LE TARIF D'OU IL
 * VIENT, via /open.
 *
 * ET SURTOUT : CHAQUE PRODUIT SE CORRIGE. Un bouton ouvre un
 * menu ou l'on choisit l'univers et le fournisseur. La correction
 * est enregistree dans NOVA et s'appliquera aux analyses
 * suivantes — y compris apres un reimport du meme tarif.
 *
 * CORRIGER NE TOUCHE AUCUN CHIFFRE : cela deplace un classement,
 * jamais un prix.
 *
 * UN CHAMP MANQUANT VAUT "n/c".
 */

import { useCallback, useEffect, useState } from "react";

import {
  classer,
  getTarifs,
  oublier,
  type TarifCatalog,
  type TarifProduct,
} from "../services/tarifsService";

import { openPath } from "../services/filesService";

function formatePrice(value: number | string): string {
  if (typeof value === "number") {
    return `${value.toFixed(2).replace(".", ",")} €`;
  }

  return String(value);
}

function TarifsView() {
  const [catalog, setCatalog] = useState<TarifCatalog | null>(null);

  const [error, setError] = useState<string>("");

  const [loading, setLoading] = useState<boolean>(true);

  const [message, setMessage] = useState<string>("");

  /*
   * Le produit dont le menu de correction est ouvert.
   */
  const [editing, setEditing] = useState<string>("");

  const [choiceUnivers, setChoiceUnivers] =
    useState<string>("");

  const [choiceSupplier, setChoiceSupplier] =
    useState<string>("");

  const load = useCallback(() => {
    setLoading(true);

    getTarifs()
      .then((value) => {
        setCatalog(value);
        setError("");
      })
      .catch(() => {
        setCatalog(null);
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

  function beginEdit(product: TarifProduct) {
    const key = `${product.document_path}-${product.name}`;

    if (editing === key) {
      setEditing("");

      return;
    }

    setEditing(key);
    setChoiceUnivers(product.univers || "");
    setChoiceSupplier(product.supplier || "");
  }

  async function save(product: TarifProduct) {
    const result = await classer({
      document: product.document,
      name: product.name,
      univers: choiceUnivers,
      supplier: choiceSupplier,
    });

    setMessage(result.message);
    setEditing("");
    load();
  }

  async function restore(product: TarifProduct) {
    const result = await oublier({
      document: product.document,
      name: product.name,
    });

    setMessage(result.message);
    setEditing("");
    load();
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

  const universes = catalog.choices?.universes || [];

  const suppliers = catalog.choices?.suppliers || [];

  return (
    <section className="nova-tarifs">
      <header className="nova-tarifs-head">
        <h2>Tarifs</h2>

        <p className="nova-tarifs-summary">
          {catalog.products} produit(s) dans{" "}
          {catalog.universes.length} univers,
          depuis {catalog.documents.length} document(s).
          {catalog.corrections?.corrections > 0 &&
            ` ${catalog.corrections.corrections} correction(s) ` +
              "enregistree(s)."}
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
                        {type.products.map((product) => {
                          const key =
                            `${product.document_path}-${product.name}`;

                          const isEditing = editing === key;

                          return (
                            <li key={key}>
                              <button
                                className="nova-tarifs-wine"
                                onClick={() =>
                                  openProduct(product)
                                }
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
                                  {product.contenance} ·{" "}
                                  {product.gencode} ·{" "}
                                  {product.packaging} ·{" "}
                                  {product.degree}
                                </span>

                                <span className="nova-tarifs-wine-source">
                                  {product.document}
                                  {product.corrected
                                    ? " · corrige"
                                    : ""}
                                </span>
                              </button>

                              <button
                                className="nova-tarifs-edit"
                                onClick={() =>
                                  beginEdit(product)
                                }
                                title="Changer l'univers ou le fournisseur"
                              >
                                Deplacer
                              </button>

                              {isEditing && (
                                <div className="nova-tarifs-editor">
                                  <label>
                                    Univers
                                    <select
                                      value={choiceUnivers}
                                      onChange={(event) =>
                                        setChoiceUnivers(
                                          event.target.value,
                                        )
                                      }
                                    >
                                      <option value="">
                                        inchange
                                      </option>

                                      {universes.map((item) => (
                                        <option
                                          key={item}
                                          value={item}
                                        >
                                          {item}
                                        </option>
                                      ))}
                                    </select>
                                  </label>

                                  <label>
                                    Fournisseur
                                    <select
                                      value={choiceSupplier}
                                      onChange={(event) =>
                                        setChoiceSupplier(
                                          event.target.value,
                                        )
                                      }
                                    >
                                      <option value="">
                                        inchange
                                      </option>

                                      {suppliers.map((item) => (
                                        <option
                                          key={item}
                                          value={item}
                                        >
                                          {item}
                                        </option>
                                      ))}
                                    </select>
                                  </label>

                                  <button
                                    className="nova-primary"
                                    onClick={() => save(product)}
                                  >
                                    Enregistrer
                                  </button>

                                  <button
                                    className="nova-ghost"
                                    onClick={() => restore(product)}
                                  >
                                    Retablir
                                  </button>

                                  <p className="nova-tarifs-editor-note">
                                    Cette correction deplace le
                                    classement. Elle ne modifie ni
                                    le prix, ni les droits, ni la
                                    TVA.
                                  </p>
                                </div>
                              )}
                            </li>
                          );
                        })}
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
