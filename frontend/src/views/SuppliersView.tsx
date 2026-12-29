import { useEffect, useState } from "react";

import {
  getSupplierFolders,
  getSuppliers,
  linkSupplierFolder,
} from "../services/suppliersService";
import { openPath } from "../services/filesService";

import type { SupplierRecord } from "../types/supplierRecord";
import type { SupplierFolderOption } from "../services/suppliersService";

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
 * Le second cas manquait : deposer un dossier ne le faisait
 * apparaitre nulle part tant que l'analyse n'avait pas tourne,
 * et son contenu restait inatteignable.
 *
 * L'OUVERTURE passe par le backend, qui lance l'explorateur sur
 * le dossier reel. Le chemin est verifie cote serveur : NOVA
 * n'ouvre que ce qui se trouve sous ses emplacements connus.
 */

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

  const [loading, setLoading] = useState(true);
  const [folders, setFolders] = useState<SupplierFolderOption[]>([]);
  const [folderError, setFolderError] = useState("");
  const [linkingSupplier, setLinkingSupplier] = useState("");
  const [selectedFolder, setSelectedFolder] = useState("");
  const [linking, setLinking] = useState(false);

  async function refreshSuppliers() {
    const value = await getSuppliers();
    setSuppliers(value);
    setError("");
  }

  useEffect(() => {
    let active = true;

    const suppliersRequest = getSuppliers()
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
      });
    const foldersRequest = getSupplierFolders()
      .then((value) => {
        if (active) {
          setFolders(value.folders);
          setFolderError("");
        }
      })
      .catch((cause) => {
        if (active) {
          setFolderError(
            cause instanceof Error
              ? cause.message
              : "Dossiers indisponibles.",
          );
        }
      });

    Promise.all([suppliersRequest, foldersRequest])
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  async function associateFolder() {
    if (!linkingSupplier || !selectedFolder) return;
    setLinking(true);
    setFolderError("");
    try {
      await linkSupplierFolder(linkingSupplier, selectedFolder);
      await refreshSuppliers();
      setLinkingSupplier("");
      setSelectedFolder("");
      setNote("Dossier fournisseur associé.");
    } catch (cause) {
      setFolderError(
        cause instanceof Error
          ? cause.message
          : "Association du dossier impossible.",
      );
    } finally {
      setLinking(false);
    }
  }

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
          {withoutFolder} fournisseur(s) n'ont pas de dossier associé. Cliquez
          sur leur ligne pour choisir un dossier réel dans Documents.
        </p>
      )}

      <div className="nova-supplier-list">
        {read.map((supplier) => (
          <button
            key={supplier.name}
            className="nova-supplier-row"
            onClick={() => {
              if (supplier.folder) {
                void open(supplier.folder, supplier.name);
                return;
              }
              setLinkingSupplier(supplier.name);
              setSelectedFolder("");
            }}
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
                : "Associer un dossier"}
            </span>
          </button>
        ))}
      </div>

      {linkingSupplier && (
        <section className="nova-orders-section">
          <h2>Associer un dossier à {linkingSupplier}</h2>
          {folders.length === 0 ? (
            <p className="nova-mode-help">
              {folderError || "Aucun dossier disponible dans Documents."}
            </p>
          ) : (
            <div className="nova-import-actions">
              <select
                className="nova-field-input"
                value={selectedFolder}
                onChange={(event) => setSelectedFolder(event.target.value)}
              >
                <option value="">Choisir un dossier existant</option>
                {folders.map((folder) => (
                  <option key={folder.path} value={folder.path}>
                    {folder.path}
                  </option>
                ))}
              </select>
              <button
                type="button"
                className="nova-primary"
                disabled={linking || !selectedFolder}
                onClick={() => void associateFolder()}
              >
                {linking ? "Association..." : "Associer"}
              </button>
              <button
                type="button"
                className="nova-ghost"
                onClick={() => setLinkingSupplier("")}
              >
                Annuler
              </button>
            </div>
          )}
          {folderError && <p role="alert">{folderError}</p>}
        </section>
      )}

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
    </div>
  );
}
