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
 * POURQUOI PLUS D'OFFRES ICI : le composeur piochait ses produits
 * dans la route /offers, qui n'etait qu'une recopie du catalogue
 * (fournisseur, designation, EAN, prix). Le module Offres a ete
 * retire parce qu'il doublonnait les tarifs ; le composeur prend
 * donc maintenant le catalogue la ou il vit vraiment.
 *
 * AUCUN PRIX N'EST INVENTE : la liste des fournisseurs vient des
 * documents importes. Elle reste vide tant qu'il n'y en a pas, et
 * l'interface le dit.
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

function compute(lines: OrderLinePayload[]) {
  const ht = lines.reduce((total, line) => {
    const base = (line.quantity || 0) * (line.price || 0);

    const after = line.discount
      ? base * (1 - line.discount / 100)
      : base;

    return total + after;
  }, 0);

  const rounded = Math.round(ht * 100) / 100;

  const vat = Math.round(rounded * 0.2 * 100) / 100;

  return {
    ht: rounded,
    vat,
    ttc: Math.round((rounded + vat) * 100) / 100,
  };
}

export default function OrderBuilder({
  onCancel,
  onSubmit,
}: {
  onCancel: () => void;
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

  const totals = compute(lines);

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
    setBusy(true);

    try {
      onSubmit({
        supplier,
        client,
        note,
        lines: lines.filter(
          (line) => line.name || line.reference,
        ),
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
                {(
                  (line.quantity || 0) * (line.price || 0)
                ).toFixed(2)}{" "}
                EUR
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
          <span>TVA 20 % : {totals.vat.toFixed(2)} EUR</span>
          <span className="nova-order-ttc">
            Total TTC : {totals.ttc.toFixed(2)} EUR
          </span>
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

      <div className="nova-sectors-foot">
        <button className="nova-ghost" onClick={onCancel}>
          Annuler
        </button>

        <button
          className="nova-primary"
          onClick={submit}
          disabled={busy || !supplier}
        >
          {busy ? "Creation..." : "Creer la commande"}
        </button>
      </div>
    </div>
  );
}
