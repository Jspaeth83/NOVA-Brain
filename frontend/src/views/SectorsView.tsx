import { useEffect, useState } from "react";

import {
  getSectors,
  getWatchMode,
  saveSectors,
  saveWatchMode,
} from "../services/workspaceService";

import type { Sector } from "../types/sectors";

function SectorsView() {
  const [sectors, setSectors] = useState<Sector[]>([]);

  const [selected, setSelected] = useState<string[]>([]);

  const [showAll, setShowAll] = useState(false);

  const [status, setStatus] = useState("");

  const [busy, setBusy] = useState(false);

  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;

    Promise.all([getSectors(), getWatchMode()])
      .then(([catalog, mode]) => {
        if (!active) {
          return;
        }

        setSectors(catalog.catalog || []);
        setSelected(catalog.selected || []);
        setShowAll(Boolean(mode.show_all));
        setLoading(false);
      })
      .catch(() => {
        if (active) {
          setLoading(false);
          setStatus("Le catalogue n'a pas repondu.");
        }
      });

    return () => {
      active = false;
    };
  }, []);

  function toggle(key: string) {
    setSelected((current) =>
      current.includes(key)
        ? current.filter((item) => item !== key)
        : [...current, key],
    );
  }

  async function changeMode(next: boolean) {
    setBusy(true);
    setStatus("");

    try {
      const result = await saveWatchMode(next);

      setShowAll(result.show_all);
      setStatus(result.message);
    } catch {
      setStatus("Changement de mode impossible.");
    } finally {
      setBusy(false);
    }
  }

  async function save() {
    setBusy(true);
    setStatus("");

    try {
      const result = await saveSectors(selected);

      setSelected(result.selected || []);

      setStatus(
        `${result.message} ${result.source_count} source(s) lue(s).`,
      );
    } catch {
      setStatus("Enregistrement impossible.");
    } finally {
      setBusy(false);
    }
  }

  const sourceCount = new Set(
    sectors
      .filter((sector) => selected.includes(sector.key))
      .flatMap((sector) =>
        sector.sources
          .filter((source) => source.status !== "restreint")
          .map((source) => source.url),
      ),
  ).size;

  if (loading) {
    return (
      <div className="nova-empty">
        Lecture du catalogue...
      </div>
    );
  }

  return (
    <div className="nova-sectors">
      <p className="nova-lead-text">
        Cochez vos rayons. NOVA lit alors les sources de veille
        correspondantes : presse professionnelle francaise et
        anglophone, sans cle ni abonnement.
      </p>

      <div className="nova-mode">
        <span className="nova-mode-label">
          Etendue de la veille
        </span>

        <div className="nova-mode-switch">
          <button
            onClick={() => changeMode(false)}
            disabled={busy}
            className={
              showAll
                ? "nova-mode-option"
                : "nova-mode-option is-on"
            }
          >
            Seulement ce qui me concerne
          </button>

          <button
            onClick={() => changeMode(true)}
            disabled={busy}
            className={
              showAll
                ? "nova-mode-option is-on"
                : "nova-mode-option"
            }
          >
            Tout ce qui parait
          </button>
        </div>

        <p className="nova-mode-help">
          {showAll
            ? "NOVA rend tout ce que les flux publient, ranges par rayon et par date."
            : "NOVA ne retient que les articles qui touchent un fournisseur, une maison, un client ou un mot-cle suivi."}
        </p>
      </div>

      <div className="nova-sector-grid">
        {sectors.map((sector) => {
          const on = selected.includes(sector.key);

          return (
            <button
              key={sector.key}
              onClick={() => toggle(sector.key)}
              className={
                on ? "nova-sector is-on" : "nova-sector"
              }
            >
              <span className="nova-sector-check">
                {on ? "◉" : "○"}
              </span>

              <span className="nova-sector-label">
                {sector.label}
              </span>

              <span className="nova-sector-desc">
                {sector.description}
              </span>

              <span className="nova-sector-count">
                {sector.source_count} source
                {sector.source_count > 1 ? "s" : ""}
              </span>

              <span className="nova-sector-langs">
                {Array.from(
                  new Set(
                    sector.sources.map((s) => s.lang),
                  ),
                ).map((lang) => (
                  <span key={lang} className="nova-lang">
                    {lang.toUpperCase()}
                  </span>
                ))}
              </span>

              <span className="nova-sector-sources">
                {sector.sources.map((source) => (
                  <span
                    key={`${source.name}-${source.url}`}
                    className={source.status === "restreint" ? "is-restricted" : undefined}
                    title={source.status === "restreint" ? "Ce flux refuse actuellement les requêtes RSS de NOVA." : "Flux RSS inclus dans la veille."}
                  >
                    {source.name} ({source.lang.toUpperCase()})
                    {source.status === "restreint" ? " · accès restreint" : ""}
                  </span>
                ))}
              </span>
            </button>
          );
        })}
      </div>

      <div className="nova-sectors-foot">
        <div className="nova-sectors-summary">
          <span className="nova-sectors-total">
            {selected.length}
          </span>

          <span>
            rayon{selected.length > 1 ? "s" : ""} suivi
            {selected.length > 1 ? "s" : ""} · {sourceCount}{" "}
            source{sourceCount > 1 ? "s" : ""}
          </span>
        </div>

        <button
          className="nova-primary"
          onClick={save}
          disabled={busy}
        >
          {busy ? "Enregistrement..." : "Enregistrer"}
        </button>
      </div>

      {status && (
        <div className="nova-status">{status}</div>
      )}
    </div>
  );
}

export default SectorsView;
