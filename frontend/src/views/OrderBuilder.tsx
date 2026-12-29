import { useEffect, useMemo, useState } from "react";

import { getSuppliers } from "../services/suppliersService";

import type { SupplierRecord } from "../types/supplierRecord";

import type { OrderLinePayload } from "../services/ordersService";

/*
 * Composeur de commande.
 *
 * LE GESTE : on choisit un fournisseur, puis on compose les
 * lignes.
 *
 * LE TOTAL D'UNE LIGNE EST CALCULE AU MEME ENDROIT QUE LE TOTAL
 * GENERAL. La version precedente appliquait la remise au total
 * general mais pas a l'affichage de la ligne : une ligne a
 * 372 EUR avec 10 % de remise s'affichait a 372 EUR et ne
 * comptait que pour 334,80 dans le total. Un seul calcul,
 * desormais, pour les deux.
 *
 * AUCUNE LIGNE N'EST PERDUE EN SILENCE : une ligne remplie sans
 * designation n'est plus retiree sans rien dire. Elle est
 * signalee avant l'envoi, pour que l'utilisateur la corrige ou
 * la supprime lui-meme.
 *
 * AUCUN PRIX N'EST INVENTE : la liste des fournisseurs vient des
 * documents importes. Elle reste vide tant qu'il n'y en a pas.
 */

function emptyLine(): OrderLinePayload {
  return {
    reference: "",
    name: "",
    ean: "",
    quantity: 1,
    unit: "U",
    price: 0,
    discount: 0,
  };
}

/*
 * Le total d'une ligne, remise comprise. C'est la seule source :
 * l'affichage et le total general l'appellent tous les deux.
 */
function lineTotal(line: OrderLinePayload): number {
  const base = (line.quantity || 0) * (line.price || 0);

  const after = line.discount
    ? base * (1 - line.discount / 100)
    : base;

  return Math.round(after * 100) / 100;
}

function compute(lines: OrderLinePayload[], vatRate: number | null) {
  const ht = lines.reduce(
    (total, line) => total + lineTotal(line),
    0,
  );

  const rounded = Math.round(ht * 100) / 100;

  const vat = vatRate === null
    ? null
    : Math.round(rounded * vatRate / 100 * 100) / 100;

  return {
    ht: rounded,
    vat,
    ttc: vat === null
      ? null
      : Math.round((rounded + vat) * 100) / 100,
  };
}

/*
 * Une ligne est-elle exploitable ? Elle doit porter au moins une
 * designation ou une reference, et une quantite non nulle.
 * C'est ce qu'on exige avant d'envoyer.
 */
function usable(line: OrderLinePayload): boolean {
  return Boolean(
    (line.name || line.reference) &&
      (line.quantity || 0) !== 0,
  );
}

/*
 * Une ligne a-t-elle ete touchee ? Sert a distinguer les lignes
 * vides d'origine de celles que l'utilisateur a commence a
 * remplir, pour ne pas signaler un probleme sur une ligne qu'il
 * n'a jamais ouverte.
 */
function touched(line: OrderLinePayload): boolean {
  return Boolean(
    line.name ||
      line.reference ||
      line.ean ||
      line.price,
  );
}

export default function OrderBuilder({
  onCancel,
  onSubmit,
  vatRate,
}: {
  onCancel: () => void;
  vatRate: number | null;
  onSubmit: (payload: {
    supplier: string;
    client: string;
    note: string;
    lines: OrderLinePayload[];
  }) => void;
}) {
  const [suppliers, setSuppliers] = useState<
    SupplierRecord[]
  >([]);

  const [supplier, setSupplier] = useState("");

  const [client, setClient] = useState("");

  const [note, setNote] = useState("");

  const [lines, setLines] = useState<OrderLinePayload[]>([
    emptyLine(),
  ]);

  const [busy, setBusy] = useState(false);

  const [warning, setWarning] = useState("");

  useEffect(() => {
    let active = true;

    getSuppliers()
      .then((value) => {
        if (active) {
          setSuppliers(value || []);
        }
      })
      .catch(() => {
        if (active) {
          setSuppliers([]);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  /*
   * On ne propose que les fournisseurs qui ont reellement des
   * produits au catalogue : en choisir un sans tarif mene a une
   * commande vide.
   */
  const names = useMemo(
    () =>
      suppliers
        .filter((record) => record.products > 0)
        .map((record) => record.name)
        .sort(),
    [suppliers],
  );

  const totals = compute(lines, vatRate);

  /*
   * Les lignes que l'utilisateur a commence a remplir mais qui
   * ne sont pas exploitables : designation manquante, quantite a
   * zero. Elles sont signalees, jamais retirees en silence.
   */
  const incomplete = lines.filter(
    (line) => touched(line) && !usable(line),
  ).length;

  function updateLine(
    index: number,
    patch: Partial<OrderLinePayload>,
  ) {
    setLines((current) =>
      current.map((line, position) =>
        position === index
          ? { ...line, ...patch }
          : line,
      ),
    );
  }

  function addLine(patch: OrderLinePayload) {
    setLines((current) => [...current, patch]);
  }

  function removeLine(index: number) {
    setLines((current) =>
      current.filter((_, position) => position !== index),
    );
  }

  async function submit() {
    if (incomplete > 0) {
      setWarning(
        `${incomplete} ligne(s) incomplete(s) : il manque une ` +
          "designation, une reference, ou la quantite est a " +
          "zero. Completez-les ou retirez-les avant de creer " +
          "la commande.",
      );

      return;
    }

    setWarning("");
    setBusy(true);

    try {
      onSubmit({
        supplier,
        client,
        note,
        lines: lines.filter(usable),
      });
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="nova-orders-builder">
      <section className="nova-orders-section">
        <h2>Fournisseur et client</h2>

        <div className="nova-field-grid">
          <label className="nova-field">
            <span className="nova-field-label">
              Fournisseur
            </span>

            <select
              className="nova-field-input"
              value={supplier}
              onChange={(event) =>
                setSupplier(event.target.value)
              }
            >
              <option value="">
                Choisir un fournisseur
              </option>

              {names.map((name) => (
                <option key={name} value={name}>
                  {name}
                </option>
              ))}
            </select>
          </label>

          <label className="nova-field">
            <span className="nova-field-label">Client</span>

            <input
              className="nova-field-input"
              value={client}
              onChange={(event) =>
                setClient(event.target.value)
              }
            />
          </label>
        </div>

        {names.length === 0 && (
          <div className="nova-empty">
            Aucun fournisseur avec des produits au catalogue.
            Importez un tarif fournisseur : les fournisseurs
            apparaitront ici.
          </div>
        )}
      </section>

      <section className="nova-orders-section">
        <h2>Lignes de la commande</h2>

        <div className="nova-order-lines">
          {lines.map((line, index) => (
            <div key={index} className="nova-order-line">
              <input
                className="nova-field-input"
                placeholder="Designation"
                value={line.name}
                onChange={(event) =>
                  updateLine(index, {
                    name: event.target.value,
                  })
                }
              />

              <input
                className="nova-field-input"
                placeholder="Reference"
                value={line.reference}
                onChange={(event) =>
                  updateLine(index, {
                    reference: event.target.value,
                  })
                }
              />

              <input
                className="nova-field-input nova-order-qty"
                type="number"
                value={line.quantity}
                onChange={(event) =>
                  updateLine(index, {
                    quantity: Number(event.target.value),
                  })
                }
              />

              <input
                className="nova-field-input nova-order-price"
                type="number"
                step="0.01"
                value={line.price}
                onChange={(event) =>
                  updateLine(index, {
                    price: Number(event.target.value),
                  })
                }
              />

              <span className="nova-order-total">
                {lineTotal(line).toFixed(2)} EUR
              </span>

              <button
                className="nova-order-remove"
                onClick={() => removeLine(index)}
                title="Retirer la ligne"
              >
                ×
              </button>
            </div>
          ))}
        </div>

        <button
          className="nova-ghost"
          onClick={() => addLine(emptyLine())}
        >
          Ajouter une ligne
        </button>

        <div className="nova-order-totals">
          <span>Total HT : {totals.ht.toFixed(2)} EUR</span>
          {vatRate === null ? (
            <span>Renseignez le taux de TVA dans les coordonnées.</span>
          ) : (
            <>
              <span>
                TVA {vatRate} % : {totals.vat?.toFixed(2)} EUR
              </span>
              <span className="nova-order-ttc">
                Total TTC : {totals.ttc?.toFixed(2)} EUR
              </span>
            </>
          )}
        </div>

        <label className="nova-field">
          <span className="nova-field-label">
            Conditions et notes
          </span>

          <textarea
            className="nova-field-input"
            rows={3}
            value={note}
            onChange={(event) =>
              setNote(event.target.value)
            }
          />
        </label>
      </section>

      {warning && (
        <div className="nova-empty">{warning}</div>
      )}

      <div className="nova-sectors-foot">
        <button className="nova-ghost" onClick={onCancel}>
          Annuler
        </button>

        <button
          className="nova-primary"
          onClick={submit}
          disabled={busy || !supplier || vatRate === null}
        >
          {busy ? "Creation..." : "Creer la commande"}
        </button>
      </div>
    </div>
  );
}
