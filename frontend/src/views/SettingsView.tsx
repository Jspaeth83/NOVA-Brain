import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Compass, FileText, SlidersHorizontal } from "lucide-react";

import {
  getAnalysisThresholds,
  saveAnalysisThresholds,
} from "../services/analysisSettingsService";
import type { AnalysisThresholds } from "../services/analysisSettingsService";
import LegalNoticeView from "./LegalNoticeView";
import SectorsView from "./SectorsView";

type FieldName = keyof AnalysisThresholds;

const FIELDS: Array<{
  key: FieldName;
  label: string;
  unit: string;
  step: number;
  min: number;
  max: number;
}> = [
  { key: "supplier_dependency_warning_pct", label: "Dépendance fournisseur — alerte", unit: "% du CA", step: 0.1, min: 0, max: 100 },
  { key: "supplier_dependency_critical_pct", label: "Dépendance fournisseur — critique", unit: "% du CA", step: 0.1, min: 0, max: 100 },
  { key: "client_concentration_warning_pct", label: "Concentration client — alerte", unit: "% du CA", step: 0.1, min: 0, max: 100 },
  { key: "client_concentration_critical_pct", label: "Concentration client — critique", unit: "% du CA", step: 0.1, min: 0, max: 100 },
  { key: "inactive_months_warning", label: "Inactivité client — alerte", unit: "mois sans commande", step: 1, min: 1, max: 120 },
  { key: "inactive_months_critical", label: "Inactivité client — critique", unit: "mois sans commande", step: 1, min: 1, max: 120 },
];

const EMPTY_THRESHOLDS: AnalysisThresholds = {
  supplier_dependency_warning_pct: null,
  supplier_dependency_critical_pct: null,
  client_concentration_warning_pct: null,
  client_concentration_critical_pct: null,
  inactive_months_warning: null,
  inactive_months_critical: null,
};

function messageFrom(error: unknown): string {
  return error instanceof Error ? error.message : "Impossible de charger les réglages.";
}

export default function SettingsView() {
  const [values, setValues] = useState<AnalysisThresholds>(EMPTY_THRESHOLDS);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [section, setSection] = useState<"thresholds" | "markets" | "legal">("thresholds");

  useEffect(() => {
    let active = true;
    getAnalysisThresholds()
      .then((result) => {
        if (active) setValues(result);
      })
      .catch((cause: unknown) => {
        if (active) setError(messageFrom(cause));
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  function updateField(key: FieldName, raw: string) {
    const value = raw === "" ? null : Number(raw);
    setValues((current) => ({ ...current, [key]: value }));
    setStatus("");
  }

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSaving(true);
    setError("");
    setStatus("");
    try {
      setValues(await saveAnalysisThresholds(values));
      setStatus("Réglages enregistrés.");
    } catch (cause) {
      setError(messageFrom(cause));
    } finally {
      setSaving(false);
    }
  }

  async function clearThresholds() {
    setSaving(true);
    setError("");
    setStatus("");
    try {
      setValues(await saveAnalysisThresholds(EMPTY_THRESHOLDS));
      setStatus("Tous les seuils ont été effacés.");
    } catch (cause) {
      setError(messageFrom(cause));
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <nav aria-label="Sections des réglages" className="flex flex-wrap gap-3">
        <button
          type="button"
          className={section === "thresholds" ? "nova-primary" : "nova-ghost"}
          aria-current={section === "thresholds" ? "page" : undefined}
          onClick={() => setSection("thresholds")}
        >
          <SlidersHorizontal size={17} aria-hidden="true" />
          Seuils d’analyse
        </button>
        <button
          type="button"
          className={section === "markets" ? "nova-primary" : "nova-ghost"}
          aria-current={section === "markets" ? "page" : undefined}
          onClick={() => setSection("markets")}
        >
          <Compass size={17} aria-hidden="true" />
          Marchés
        </button>
        <button
          type="button"
          className={section === "legal" ? "nova-primary" : "nova-ghost"}
          aria-current={section === "legal" ? "page" : undefined}
          onClick={() => setSection("legal")}
        >
          <FileText size={17} aria-hidden="true" />
          Mentions légales
        </button>
      </nav>

      {section === "markets" ? (
        <SectorsView />
      ) : section === "legal" ? (
        <LegalNoticeView />
      ) : (
        <div className="max-w-4xl mx-auto space-y-6">
          <section className="bg-white rounded-2xl border border-zinc-200 p-6">
            <h2 className="text-xl font-semibold">Seuils d’analyse commerciale</h2>
            <p className="text-zinc-600 mt-2">
              Les alertes ne sont émises que pour les seuils que vous définissez.
              Aucune valeur n’est préremplie. La dépendance et la concentration
              sont calculées sur le chiffre d’affaires réellement importé ; l’inactivité
              est mesurée par rapport à la dernière période présente dans les données.
            </p>
          </section>

          {loading ? (
            <div role="status" className="text-zinc-600">Chargement des réglages…</div>
          ) : (
            <form onSubmit={save} className="bg-white rounded-2xl border border-zinc-200 p-6 space-y-5">
              <div className="grid md:grid-cols-2 gap-5">
                {FIELDS.map(({ key, label, unit, step, min, max }) => (
                  <label key={key} className="block space-y-2">
                    <span className="block font-medium">{label}</span>
                    <span className="flex items-center gap-3">
                      <input
                        type="number"
                        min={min}
                        max={max}
                        step={step}
                        value={values[key] ?? ""}
                        onChange={(event) => updateField(key, event.target.value)}
                        placeholder="Non configuré"
                        className="w-full rounded-xl border border-zinc-300 px-3 py-2"
                      />
                      <span className="shrink-0 text-sm text-zinc-500">{unit}</span>
                    </span>
                  </label>
                ))}
              </div>

              {error && <p role="alert" className="text-red-700">{error}</p>}
              {status && <p role="status" className="text-green-700">{status}</p>}

              <div className="flex items-center gap-3">
                <button type="submit" className="nova-primary" disabled={saving}>
                  {saving ? "Enregistrement…" : "Enregistrer"}
                </button>
                <button
                  type="button"
                  className="nova-ghost"
                  disabled={saving}
                  onClick={clearThresholds}
                >
                  Effacer les seuils
                </button>
              </div>
            </form>
          )}
        </div>
      )}
    </div>
  );
}
