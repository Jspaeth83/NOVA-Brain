import { useEffect, useState } from "react";

import { getSuppliers } from "../services/suppliersService";
import { openPath, tauriAvailable } from "../services/filesService";

import type { SupplierRecord } from "../types/supplierRecord";

/*
 * Fournisseurs.
 *
 * Chaque fournisseur ouvre le dossier REEL de ses documents sur
 * le disque. L'ouverture passe par Tauri : c'est le seul moyen
 * d'atteindre l'explorateur Windows depuis l'application. Hors
 * Tauri, NOVA copie le chemin et le dit — il ne promet pas une
 * action qu'il ne peut pas tenir.
 */

export default function SuppliersView() {
  const [suppliers, setSuppliers] = useState<
    SupplierRecord[]
  >([]);

  const [error, setError] = useState("");

  const [note, setNote] = useState("");

  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;

    getSuppliers()
      .then((value) => {
        if (active) {
          setSuppliers(value);
          setError("");
        }
      })
      .catch((cause) => {
        if (active) {
          setError(
            cause instanceof Error
              ? cause.message
              : "Liste indisponible.",
          );
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  async function open(folder: string, name: string) {
    const result = await openPath(folder);

    setNote(`${name} : ${result.message}`);
  }

  if (loading) {
    return (
      <div className="nova-empty">
        Lecture des fournisseurs...
      </div>
    );
  }

  if (error) {
    return (
      <div className="nova-empty">{error}</div>
    );
  }

  if (suppliers.length === 0) {
    return (
      <div className="nova-empty">
        Aucun fournisseur identifie. Importez vos documents
        metier : NOVA les detectera automatiquement.
      </div>
    );
  }

  return (
    <div className="nova-suppliers">
      <p className="nova-lead-text">
        {suppliers.length} fournisseur(s). Chacun ouvre le
        dossier de ses documents sur votre disque.
      </p>

      {!tauriAvailable() && (
        <p className="nova-mode-help">
          L'ouverture directe d'un dossier demande
          l'application de bureau. Dans le navigateur, le
          chemin est copie : collez-le dans votre explorateur.
        </p>
      )}

      <div className="nova-supplier-list">
        {suppliers.map((supplier) => (
          <button
            key={supplier.name}
            className="nova-supplier-row"
            onClick={() =>
              open(supplier.folder, supplier.name)
            }
            disabled={!supplier.folder}
          >
            <span className="nova-supplier-name">
              {supplier.name}
            </span>

            <span className="nova-supplier-metrics">
              <span>
                {supplier.revenue.toLocaleString(
                  "fr-FR",
                  {
                    minimumFractionDigits: 2,
                    maximumFractionDigits: 2,
                  },
                )}{" "}
                EUR
              </span>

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

      {note && (
        <div className="nova-status">{note}</div>
      )}
    </div>
  );
}
