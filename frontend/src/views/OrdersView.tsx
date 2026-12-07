import { useEffect, useState } from "react";

import {
  createOrder,
  exportOrder,
  getOrders,
  getTemplate,
  makeProforma,
} from "../services/ordersService";

import { openPath } from "../services/filesService";

import type {
  CompanyDetails,
  Order,
  OrderPlan,
} from "../types/orders";

import CompanyForm from "./CompanyForm";
import OrderBuilder from "./OrderBuilder";

type Mode = "liste" | "creation" | "coordonnees";

type Produced = {
  path: string;
  message: string;
};

/*
 * Commandes et factures pro forma.
 *
 * LE GESTE PRATIQUE : choisir un fournisseur, ajouter des lignes
 * de produits depuis le catalogue deja importe, puis sortir un
 * bon de commande ou une facture pro forma.
 *
 * DEUX EMPLACEMENTS, ET C'EST VOLONTAIRE :
 *
 *   - le registre des commandes vit dans les donnees de NOVA,
 *     invisibles et sauvegardees ;
 *   - les FICHIERS produits vont dans Documents\NOVA\Commandes,
 *     visibles, imprimables, transmissibles.
 *
 * OUVRIR LE DOCUMENT : des qu'un fichier est produit, NOVA propose
 * de l'ouvrir. L'ouverture passe par le backend, qui lance
 * l'application par defaut — Excel, Word, ce qui est installe.
 * Le chemin reste affiche sous le bouton : il n'y a jamais rien a
 * chercher a la main.
 */

export default function OrdersView() {
  const [plan, setPlan] = useState<OrderPlan | null>(null);

  const [mode, setMode] = useState<Mode>("liste");

  const [company, setCompany] =
    useState<CompanyDetails | null>(null);

  const [error, setError] = useState("");

  const [note, setNote] = useState("");

  const [produced, setProduced] =
    useState<Produced | null>(null);

  const [loading, setLoading] = useState(true);

  async function reload() {
    try {
      const value = await getOrders();

      setPlan(value);
      setCompany(value.company);
      setError("");
    } catch (cause) {
      setError(
        cause instanceof Error
          ? cause.message
          : "Commandes indisponibles.",
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    reload();
  }, []);

  async function open(path: string) {
    const result = await openPath(path);

    setNote(result.message);
  }

  async function create(payload: {
    supplier: string;
    client: string;
    note: string;
    lines: Array<{
      reference: string;
      name: string;
      ean: string;
      quantity: number;
      unit: string;
      price: number;
      discount: number;
    }>;
  }) {
    try {
      const result = await createOrder(payload);

      setNote(result.message);
      setMode("liste");

      await reload();
    } catch {
      setNote("Creation impossible.");
    }
  }

  async function proforma(order: Order) {
    try {
      const result = await makeProforma(order.number);

      setNote(result.message);

      await reload();
    } catch {
      setNote("Production impossible.");
    }
  }

  async function write(order: Order) {
    try {
      const result = await exportOrder(order.number);

      setNote(result.message);

      if (result.success && result.path) {
        setProduced({
          path: result.path,
          message: result.message,
        });
      }
    } catch {
      setNote("Enregistrement impossible.");
    }
  }

  async function template(kind: string) {
    try {
      const result = await getTemplate(kind);

      setNote(result.message);

      if (result.success && result.path) {
        setProduced({
          path: result.path,
          message: result.message,
        });
      }
    } catch {
      setNote("Production impossible.");
    }
  }

  if (loading) {
    return (
      <div className="nova-empty">
        Lecture des commandes...
      </div>
    );
  }

  if (error) {
    return <div className="nova-empty">{error}</div>;
  }

  const orders = plan?.orders || [];

  return (
    <div className="nova-orders">
      <div className="nova-orders-tabs">
        <button
          className={
            mode === "liste"
              ? "nova-mode-option is-on"
              : "nova-mode-option"
          }
          onClick={() => setMode("liste")}
        >
          Commandes ({orders.length})
        </button>

        <button
          className={
            mode === "creation"
              ? "nova-mode-option is-on"
              : "nova-mode-option"
          }
          onClick={() => setMode("creation")}
        >
          Nouvelle commande
        </button>

        <button
          className={
            mode === "coordonnees"
              ? "nova-mode-option is-on"
              : "nova-mode-option"
          }
          onClick={() => setMode("coordonnees")}
        >
          Coordonnees
        </button>
      </div>

      {note && <div className="nova-status">{note}</div>}

      {produced && (
        <div className="nova-open-bar">
          <span className="nova-open-path">
            {produced.path}
          </span>

          <div className="nova-import-actions">
            <button
              className="nova-primary"
              onClick={() => open(produced.path)}
            >
              Ouvrir le document
            </button>

            <button
              className="nova-ghost"
              onClick={() => open(produced.path)}
            >
              Ouvrir le dossier
            </button>

            <button
              className="nova-ghost"
              onClick={() => setProduced(null)}
            >
              Fermer
            </button>
          </div>
        </div>
      )}

      {mode === "coordonnees" && company && (
        <CompanyForm
          initial={company}
          onSaved={setCompany}
        />
      )}

      {mode === "creation" && (
        <OrderBuilder
          onCancel={() => setMode("liste")}
          onSubmit={create}
        />
      )}

      {mode === "liste" && (
        <>
          <section className="nova-orders-section">
            <h2>Modeles a telecharger</h2>

            <p className="nova-mode-help">
              Un classeur vierge a remplir dans Excel, ou a
              reutiliser comme base. Enregistre dans{" "}
              {plan?.folder}.
            </p>

            <div className="nova-import-actions">
              <button
                className="nova-ghost"
                onClick={() => template("commande")}
              >
                Modele de bon de commande
              </button>

              <button
                className="nova-ghost"
                onClick={() => template("proforma")}
              >
                Modele de facture pro forma
              </button>
            </div>
          </section>

          {orders.length === 0 && (
            <div className="nova-empty">
              Aucune commande. Creez-en une pour produire un bon
              de commande ou une facture pro forma.
            </div>
          )}

          {orders.length > 0 && (
            <section className="nova-orders-section">
              <h2>Commandes enregistrees</h2>

              {orders.map((order) => (
                <article
                  key={order.number}
                  className="nova-signal"
                >
                  <div className="nova-signal-meta">
                    <span className="nova-signal-source">
                      {order.number}
                    </span>

                    <span>{order.created}</span>

                    {order.status === "proforma" && (
                      <span className="nova-tag">
                        {order.proforma_number}
                      </span>
                    )}

                    <span className="nova-tag">
                      {order.total_ttc.toLocaleString(
                        "fr-FR",
                        {
                          minimumFractionDigits: 2,
                          maximumFractionDigits: 2,
                        },
                      )}{" "}
                      EUR TTC
                    </span>
                  </div>

                  <h3 className="nova-signal-title">
                    {order.supplier || "Fournisseur non nomme"}
                    {order.client
                      ? ` — ${order.client}`
                      : ""}
                  </h3>

                  <p className="nova-signal-summary">
                    {order.lines.length} ligne
                    {order.lines.length > 1 ? "s" : ""}
                    {" · "}HT{" "}
                    {order.total_ht.toLocaleString(
                      "fr-FR",
                      {
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2,
                      },
                    )}{" "}
                    EUR{" · "}TVA {order.vat_rate} %
                  </p>

                  <div className="nova-signal-actions">
                    <button
                      className="nova-ghost"
                      onClick={() => write(order)}
                    >
                      Enregistrer dans Documents
                    </button>

                    {!order.proforma_number && (
                      <button
                        className="nova-ghost"
                        onClick={() => proforma(order)}
                      >
                        Produire la pro forma
                      </button>
                    )}
                  </div>
                </article>
              ))}
            </section>
          )}
        </>
      )}
    </div>
  );
}
