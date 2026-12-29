import { useState } from "react";

import type { CompanyDetails } from "../types/orders";

import { saveCompany } from "../services/ordersService";

const EMPTY: CompanyDetails = {
  name: "",
  address: "",
  postal: "",
  city: "",
  email: "",
  phone: "",
  siret: "",
  vat: "",
  vat_rate: null,
};

const FIELDS: Array<{
  key: keyof CompanyDetails;
  label: string;
}> = [
  { key: "name", label: "Raison sociale" },
  { key: "address", label: "Adresse" },
  { key: "postal", label: "Code postal" },
  { key: "city", label: "Ville" },
  { key: "email", label: "Courriel" },
  { key: "phone", label: "Telephone" },
  { key: "siret", label: "SIRET" },
  { key: "vat", label: "TVA intracom" },
  { key: "vat_rate", label: "Taux de TVA (%)" },
];

/*
 * Coordonnees de l'emetteur.
 *
 * Elles figurent en tete de chaque bon de commande et de chaque
 * facture pro forma. Tant qu'elles sont vides, le document se
 * produit quand meme : NOVA n'invente aucune mention legale.
 */

export default function CompanyForm({
  initial,
  onSaved,
}: {
  initial: CompanyDetails;
  onSaved?: (values: CompanyDetails) => void;
}) {
  const [values, setValues] = useState<CompanyDetails>(
    initial || EMPTY,
  );

  const [note, setNote] = useState("");

  const [busy, setBusy] = useState(false);

  function update(key: keyof CompanyDetails, value: string) {
    setValues((current) => ({
      ...current,
      [key]:
        key === "vat_rate"
          ? value.trim() === ""
            ? null
            : Number(value)
          : value,
    }));
  }

  async function save() {
    setBusy(true);
    setNote("");

    try {
      const result = await saveCompany(values);

      setValues(result.company);
      setNote(result.message);

      onSaved?.(result.company);
    } catch (cause) {
      setNote(
        cause instanceof Error
          ? cause.message
          : "Enregistrement impossible.",
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="nova-orders-section">
      <h2>Coordonnees de l'emetteur</h2>

      <p className="nova-mode-help">
        Ces informations figurent en tete de chaque document. Le taux de TVA
        est requis pour calculer les commandes et n'a pas de valeur par défaut.
      </p>

      <div className="nova-field-grid">
        {FIELDS.map((field) => (
          <label key={field.key} className="nova-field">
            <span className="nova-field-label">
              {field.label}
            </span>

            <input
              className="nova-field-input"
              type={field.key === "vat_rate" ? "number" : "text"}
              min={field.key === "vat_rate" ? 0 : undefined}
              max={field.key === "vat_rate" ? 100 : undefined}
              step={field.key === "vat_rate" ? "0.01" : undefined}
              value={values[field.key] ?? ""}
              onChange={(event) =>
                update(field.key, event.target.value)
              }
            />
          </label>
        ))}
      </div>

      <div className="nova-sectors-foot">
        <span className="nova-status">{note}</span>

        <button
          className="nova-primary"
          onClick={save}
          disabled={busy}
        >
          {busy ? "Enregistrement..." : "Enregistrer"}
        </button>
      </div>
    </section>
  );
}
