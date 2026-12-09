/*
 * Vue Tarifs.
 *
 * CE QU'ELLE MONTRE : les vins des catalogues fournisseurs,
 * groupes par fournisseur, puis par appellation, puis par
 * mention (AOC, IGP, Vin de France), puis par couleur. Les
 * millesimes sont dans chaque ligne.
 *
 * CHAQUE VIN EST CLIQUABLE : le clic ouvre le TARIF D'OU IL
 * VIENT, via /open. On retombe donc toujours sur le bon
 * document, celui qui porte ce vin.
 *
 * UN CHAMP MANQUANT VAUT "n/c" : la forme de chaque ligne est
 * identique, qu'il y ait un gencode ou non.
 */

import { useCallback, useEffect, useState } from "react";

import {
  getTarifs,
  type TarifCatalog,
  type TarifWine,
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
         * "Le backend est-il demarre ?" etait trompeur :
         * quand un ancien backend tourne encore sur le port,
         * le serveur repond, mais sans la route /tarifs. Il
         * faut alors ARRETER l'ancien processus et relancer,
         * pas demarrer un backend qui tourne deja.
         */
        setError(
          "Les tarifs ne repondent pas. Un backend " +
            "ancien tourne peut-etre encore : fermez la " +
            "fenetre NOVA, arretez le processus " +
            "nova-server, puis relancez.",
        );
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function openWine(wine: TarifWine) {
    const result = await openPath(wine.document_path);

    setMessage(result.message);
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

  if (!catalog || catalog.wines === 0) {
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
              <h3>Documents sans tableau reconnu</h3>

              {catalog.documents_non_lus.map((item) => (
                <button
                  key={item.path}
                  className="nova-tarifs-link"
                  onClick={() => {
                    openPath(item.path).then((r) =>
                      setMessage(r.message),
                    );
                  }}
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
          {catalog.wines} vin(s) dans{" "}
          {catalog.suppliers.length} fournisseur(s),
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

      {catalog.suppliers.map((supplier) => (
        <article
          key={supplier.supplier}
          className="nova-tarifs-supplier"
        >
          <h3 className="nova-tarifs-supplier-name">
            {supplier.supplier}
            <span className="nova-tarifs-count">
              {supplier.count} vin(s)
            </span>
          </h3>

          {supplier.appellations.map((appellation) => (
            <div
              key={appellation.appellation}
              className="nova-tarifs-appellation"
            >
              <h4>{appellation.appellation}</h4>

              {appellation.mentions.map((mention) => (
                <div
                  key={mention.mention}
                  className="nova-tarifs-mention"
                >
                  <h5>{mention.mention}</h5>

                  {mention.colors.map((color) => (
                    <div
                      key={color.color}
                      className="nova-tarifs-color"
                    >
                      <h6>{color.color}</h6>

                      <ul className="nova-tarifs-wines">
                        {color.wines.map((wine) => (
                          <li
                            key={`${wine.document_path}-${wine.name}-${wine.millesime}`}
                          >
                            <button
                              className="nova-tarifs-wine"
                              onClick={() => openWine(wine)}
                              title={`Ouvrir ${wine.document}`}
                            >
                              <span className="nova-tarifs-wine-name">
                                {wine.name}
                              </span>

                              <span className="nova-tarifs-wine-meta">
                                {wine.millesime}
                              </span>

                              <span className="nova-tarifs-wine-price">
                                {formatePrice(wine.price)}
                              </span>

                              <span className="nova-tarifs-wine-detail">
                                {wine.contenance} · {wine.gencode} ·{" "}
                                {wine.particularity}
                              </span>

                              <span className="nova-tarifs-wine-source">
                                {wine.document}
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
          <h3>Documents sans tableau reconnu</h3>

          <p className="nova-tarifs-unread-note">
            Ces documents n'ont pas de tableau de tarif
            lisible par NOVA. Ouvrez-les pour consulter
            leurs prix : rien n'est devine, donc rien
            n'est faux.
          </p>

          {catalog.documents_non_lus.map((item) => (
            <button
              key={item.path}
              className="nova-tarifs-link"
              onClick={() => {
                openPath(item.path).then((r) =>
                  setMessage(r.message),
                );
              }}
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
