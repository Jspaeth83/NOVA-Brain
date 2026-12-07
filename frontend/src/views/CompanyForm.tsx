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
      [key]: value,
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
    } catch {
      setNote("Enregistrement impossible.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="nova-orders-section">
      <h2>Coordonnees de l'emetteur</h2>

      <p className="nova-mode-help">
        Ces informations figurent en tete de chaque document.
      </p>

      <div className="nova-field-grid">
        {FIELDS.map((field) => (
          <label key={field.key} className="nova-field">
            <span className="nova-field-label">
              {field.label}
            </span>

            <input
              className="nova-field-input"
              value={values[field.key] || ""}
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
