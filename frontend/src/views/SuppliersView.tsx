import { useCallback, useEffect, useRef, useState } from "react";

import { getSuppliers } from "../services/suppliersService";
import { openPath } from "../services/filesService";

import type { SupplierRecord } from "../types/supplierRecord";

/*
 * Fournisseurs.
 *
 * DEUX POPULATIONS, ET L'INTERFACE LES SEPARE :
 *
 *   - ceux que NOVA a LUS dans les documents importes : ils
 *     portent leur chiffre d'affaires, leur part, leurs clients ;
 *   - ceux dont le dossier existe sur le disque mais dont les
 *     documents n'ont pas encore ete analyses : ils apparaissent
 *     quand meme, sans chiffres.
 *
 * CE QUI BLOQUAIT CET ONGLET, ET POURQUOI :
 *
 * /suppliers construit la memoire metier si elle n'existe pas
 * encore. Sur un dossier complet, cela prend du temps. La vue
 * n'avait AUCUN delai maximal, contrairement au Centre qui en a
 * un de huit secondes : elle restait donc sur "Lecture des
 * fournisseurs..." aussi longtemps que la construction durait,
 * et on croyait qu'elle ne s'etait pas activee.
 *
 * Elle a desormais le meme delai que le Centre, et elle dit
 * lequel des deux cas se produit : la lecture dure, ou le
 * serveur ne repond pas. Elle recharge aussi a la demande.
 */

const TIMEOUT = 12000;

function withDeadline<T>(work: Promise<T>): Promise<T> {
  return Promise.race([
    work,
    new Promise<T>((_, reject) => {
      window.setTimeout(
        () => reject(new Error("delai")),
        TIMEOUT,
      );
    }),
  ]);
}

function money(value: number): string {
  return value.toLocaleString("fr-FR", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

export default function SuppliersView() {
  const [suppliers, setSuppliers] = useState<
    SupplierRecord[]
  >([]);

  const [error, setError] = useState("");

  const [note, setNote] = useState("");

  const [slow, setSlow] = useState(false);

  const [loading, setLoading] = useState(true);

  const [token, setToken] = useState(0);

  const timer = useRef<number | null>(null);

  const load = useCallback(() => {
    setToken((value) => value + 1);
  }, []);

  useEffect(() => {
    let active = true;

    setLoading(true);
    setError("");
    setSlow(false);

    /*
     * Au bout de trois secondes, on dit a l'utilisateur que la
     * lecture dure : la page n'est pas figee, elle travaille.
     */
    timer.current = window.setTimeout(() => {
      if (active) {
        setSlow(true);
      }
    }, 3000);

    withDeadline(getSuppliers())
      .then((value) => {
        if (active) {
          setSuppliers(value);
          setError("");
        }
      })
      .catch((cause) => {
        if (!active) {
          return;
        }

        const message =
          cause instanceof Error ? cause.message : "";

        if (message === "delai") {
          setError(
            "La lecture prend plus de temps que prevu. " +
              "NOVA construit encore sa memoire : " +
              "patientez, puis cliquez sur Relire.",
          );
        } else {
          setError(
            "Liste des fournisseurs indisponible. " +
              "Un backend ancien tourne peut-etre encore : " +
              "fermez NOVA, arretez nova-server, " +
              "puis relancez.",
          );
        }
      })
      .finally(() => {
        if (timer.current !== null) {
          window.clearTimeout(timer.current);
          timer.current = null;
        }

        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;

      if (timer.current !== null) {
        window.clearTimeout(timer.current);
        timer.current = null;
      }
    };
  }, [token]);

  async function open(folder: string, name: string) {
    if (!folder) {
      setNote(
        `${name} : aucun dossier retrouve pour ce ` +
          "fournisseur.",
      );

      return;
    }

    const result = await openPath(folder);

    setNote(
      result.message
        ? `${name} : ${result.message}`
        : `${name} : ${folder}`,
    );
  }

  if (loading) {
    return (
      <div className="nova-empty">
        {slow
          ? "Lecture des fournisseurs... NOVA construit sa memoire, " +
            "cela peut prendre un moment la premiere fois."
          : "Lecture des fournisseurs..."}
      </div>
    );
  }

  if (error) {
    return (
      <div className="nova-empty">
        <p>{error}</p>

        <button className="nova-ghost" onClick={load}>
          Relire
        </button>
      </div>
    );
  }

  if (suppliers.length === 0) {
    return (
      <div className="nova-empty">
        Aucun fournisseur identifie. Importez vos documents
        metier : NOVA les detectera automatiquement.

        <button className="nova-ghost" onClick={load}>
          Relire
        </button>
      </div>
    );
  }

  const read = suppliers.filter(
    (supplier) => supplier.known,
  );

  const waiting = suppliers.filter(
    (supplier) => !supplier.known,
  );

  const withoutFolder = read.filter(
    (supplier) => !supplier.folder,
  ).length;

  return (
    <div className="nova-suppliers">
      <p className="nova-lead-text">
        {read.length} fournisseur(s) lu(s) dans vos documents.
        {waiting.length > 0 &&
          ` ${waiting.length} dossier(s) deposes, pas encore analyses.`}
      </p>

      {withoutFolder > 0 && (
        <p className="nova-mode-help">
          {withoutFolder} fournisseur(s) lu(s) n'ont pas de
          dossier correspondant sur le disque : NOVA ne peut pas
          les ouvrir, et le dit plutot que de mener ailleurs.
        </p>
      )}

      <div className="nova-supplier-list">
        {read.map((supplier) => (
          <button
            key={supplier.name}
            className="nova-supplier-row"
            onClick={() =>
              open(supplier.folder, supplier.name)
            }
            disabled={!supplier.folder}
            title={supplier.folder || undefined}
          >
            <span className="nova-supplier-name">
              {supplier.name}
            </span>

            <span className="nova-supplier-metrics">
              <span>{money(supplier.revenue)} EUR</span>

              <span>
                {supplier.share.toFixed(1)} % du CA
              </span>

              <span>
                {supplier.clients} client
                {supplier.clients > 1 ? "s" : ""}
              </span>

              {supplier.products > 0 && (
                <span>
                  {supplier.products} produit
                  {supplier.products > 1 ? "s" : ""}
                </span>
              )}
            </span>

            <span className="nova-supplier-open">
              {supplier.folder
                ? "Ouvrir le dossier"
                : "aucun dossier"}
            </span>
          </button>
        ))}
      </div>

      {waiting.length > 0 && (
        <section className="nova-orders-section">
          <h2>Dossiers en attente d'analyse</h2>

          <p className="nova-mode-help">
            Ces dossiers sont sur votre disque, mais leurs
            documents n'ont pas encore ete lus : ils ne portent
            donc aucun chiffre. Leur contenu reste ouvrable.
          </p>

          <div className="nova-supplier-list">
            {waiting.map((supplier) => (
              <button
                key={supplier.folder}
                className="nova-supplier-row"
                onClick={() =>
                  open(supplier.folder, supplier.name)
                }
                title={supplier.folder}
              >
                <span className="nova-supplier-name">
                  {supplier.name}
                </span>

                <span className="nova-supplier-metrics">
                  <span className="nova-tag">
                    pas encore lu
                  </span>
                </span>

                <span className="nova-supplier-open">
                  Ouvrir le dossier
                </span>
              </button>
            ))}
          </div>
        </section>
      )}

      {note && (
        <div className="nova-status">{note}</div>
      )}

      <button className="nova-ghost" onClick={load}>
        Relire
      </button>
    </div>
  );
}
