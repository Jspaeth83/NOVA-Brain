import { useEffect, useMemo, useState } from "react";

import { getOffers } from "../services/offersService";

import type { Offer } from "../types/offer";

import type { OrderLinePayload } from "../services/ordersService";

/*
 * Composeur de commande.
 *
 * LE GESTE : on choisit un fournisseur, puis on pioche dans le
 * catalogue que NOVA connait deja — les produits et prix extraits
 * des tarifs importes. Aucun prix n'est invente : la liste vient
 * des documents de l'utilisateur, et reste vide tant qu'il n'en a
 * pas depose.
 *
 * Les fournisseurs proposes sont ceux qui ont REELLEMENT des
 * produits au catalogue. Proposer un fournisseur sans tarif
 * mene a une liste vide et a une deception.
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

function toLine(offer: Offer): OrderLinePayload {
  return {
    reference: offer.ean13 || "",
    name: offer.product,
    ean: offer.ean13 || "",
    quantity: 1,
    unit: "U",
    price: offer.price || 0,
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
  const [offers, setOffers] = useState<Offer[]>([]);

  const [supplier, setSupplier] = useState("");

  const [client, setClient] = useState("");

  const [note, setNote] = useState("");

  const [filter, setFilter] = useState("");

  const [lines, setLines] = useState<OrderLinePayload[]>([
    emptyLine(),
  ]);

  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let active = true;

    getOffers()
      .then((value) => {
        if (active) {
          setOffers(value || []);
        }
      })
      .catch(() => {
        if (active) {
          setOffers([]);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  const suppliers = useMemo(() => {
    const names = new Set<string>();

    offers.forEach((offer) => {
      if (offer.supplier) {
        names.add(offer.supplier);
      }
    });

    return Array.from(names).sort();
  }, [offers]);

  const catalogue = useMemo(() => {
    const needle = filter.trim().toLowerCase();

    return offers
      .filter((offer) =>
        supplier ? offer.supplier === supplier : true,
      )
      .filter((offer) =>
        needle
          ? offer.product.toLowerCase().includes(needle)
          : true,
      )
      .slice(0, 60);
  }, [offers, supplier, filter]);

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
                Tous les fournisseurs du catalogue
              </option>

              {suppliers.map((name) => (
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
      </section>

      <section className="nova-orders-section">
        <h2>Catalogue</h2>

        {offers.length === 0 && (
          <div className="nova-empty">
            Aucun produit au catalogue. Importez un tarif
            fournisseur : les lignes se rempliront a partir de vos
            propres prix.
          </div>
        )}

        {offers.length > 0 && (
          <>
            <input
              className="nova-field-input nova-order-search"
              placeholder="Rechercher un produit..."
              value={filter}
              onChange={(event) =>
                setFilter(event.target.value)
              }
            />

            <div className="nova-catalogue">
              {catalogue.map((offer, index) => (
                <button
                  key={`${offer.ean13}-${index}`}
                  className="nova-catalogue-item"
                  onClick={() => addLine(toLine(offer))}
                >
                  <span className="nova-catalogue-name">
                    {offer.product}
                  </span>

                  <span className="nova-catalogue-meta">
                    {offer.supplier}
                    {" · "}
                    {offer.price.toFixed(2)} EUR
                  </span>
                </button>
              ))}
            </div>
          </>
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
