import { useEffect, useState } from "react";
import type { ReactNode } from "react";

import type { RefreshResult } from "../types/diagnostics";

import { refreshAnalysis } from "../services/actionsService";

/*
 * Analyse des documents.
 *
 * CE QUI A CHANGE : l'attente est desormais NOMMEE.
 *
 * Cette vue lance /refresh, qui force un recalcul complet de la
 * memoire : lecture des 329 documents, rapprochement des
 * libelles, construction des opportunites. Sur un dossier reel,
 * cela prend plusieurs dizaines de secondes.
 *
 * L'ecran restait sur "Analyse en cours..." sans autre
 * information, et rien ne distinguait une analyse longue d'une
 * analyse bloquee. Deux ajouts, sans toucher au calcul :
 *
 *   - un compteur de secondes ecoulees, qui prouve que
 *     l'application n'est pas figee ;
 *   - une phrase qui dit ce qui se passe, et pourquoi la
 *     prochaine ouverture sera immediate.
 */

export default function AnalysisView() {
  const [result, setResult] =
    useState<RefreshResult | null>(null);

  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [seconds, setSeconds] = useState(0);

  async function run() {
    setBusy(true);
    setError("");
    setSeconds(0);

    try {
      setResult(await refreshAnalysis());
    } catch (cause) {
      setError(
        cause instanceof Error
          ? cause.message
          : "Analyse impossible.",
      );
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    run();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  /*
   * Le compteur ne tourne que pendant l'attente : c'est lui qui
   * montre que quelque chose progresse encore.
   */
  useEffect(() => {
    if (!busy) {
      return;
    }

    const timer = window.setInterval(() => {
      setSeconds((value) => value + 1);
    }, 1000);

    return () => {
      window.clearInterval(timer);
    };
  }, [busy]);

  if (error) {
    return (
      <Card title="Analyse des documents">
        <div className="text-red-500 mb-4">{error}</div>

        <button
          onClick={run}
          className="px-6 py-4 rounded-2xl bg-blue-600 text-white"
        >
          Relancer
        </button>
      </Card>
    );
  }

  if (!result) {
    return (
      <Card title="Analyse des documents">
        {busy ? (
          <div className="space-y-3">
            <div>Analyse en cours... {seconds} s</div>

            <p className="text-zinc-500 text-sm">
              NOVA relit vos documents et reconstruit sa memoire
              commerciale. Sur un dossier complet, cela demande
              plusieurs dizaines de secondes. La prochaine
              ouverture sera immediate : le resultat est mis en
              cache.
            </p>
          </div>
        ) : (
          "Chargement..."
        )}
      </Card>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <div className="bg-gradient-to-r from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-10 shadow-2xl">
        <h1 className="text-5xl font-black">Analyse des documents</h1>

        <p className="text-zinc-300 mt-3">
          Ce que NOVA a lu, d'ou il l'a deduit, et ce qu'il a ecarte.
        </p>
      </div>

      <div className="grid md:grid-cols-2 xl:grid-cols-4 gap-5">
        <Stat title="Lignes de vente" value={result.sales} />
        <Stat title="Clients" value={result.clients} />
        <Stat title="Fournisseurs" value={result.suppliers} />
        <Stat title="Produits" value={result.products} />
      </div>

      <Card title="Chiffres lus">
        <Row label="Chiffre d'affaires" value={money(result.revenue)} />
        <Row label="Commissions" value={money(result.commission)} />

        {result.reference_sheet && (
          <Row
            label="Feuille de reference"
            value={result.reference_sheet}
          />
        )}

        <Row
          label="Rapprochements declares"
          value={String(result.aliases_declared)}
        />
      </Card>

      {(result.origins?.length ?? 0) > 0 && (
        <Card title="Origine des documents">
          <p className="text-zinc-500 text-sm mb-4">
            Le fournisseur est deduit du chemin du dossier, sinon de
            l'en-tete du document.
          </p>

          {result.origins?.map((origin, index) => (
            <div
              key={index}
              className="py-3 border-b border-zinc-100"
            >
              <div className="font-medium">{origin.document}</div>

              <div className="text-sm text-zinc-500">
                Fournisseur :{" "}
                <span className="font-semibold text-zinc-800">
                  {origin.supplier || "non identifie"}
                </span>
                {origin.house ? ` - Maison : ${origin.house}` : ""}
                {origin.source ? ` (source : ${origin.source})` : ""}
              </div>
            </div>
          ))}
        </Card>
      )}

      {(result.documents_read?.length ?? 0) > 0 && (
        <Card title="Documents et feuilles lus">
          {result.documents_read?.map((entry, index) => (
            <div
              key={index}
              className="py-3 border-b border-zinc-100"
            >
              <div className="font-medium">
                {entry.document}
                {entry.sheet && entry.sheet !== entry.document
                  ? ` - ${entry.sheet}`
                  : ""}
              </div>

              <div className="text-sm text-zinc-500">
                {entry.kind} - {entry.rows} ligne(s)
                {entry.roles?.length
                  ? ` - colonnes : ${entry.roles.join(", ")}`
                  : ""}
                {entry.merged
                  ? ` - ${entry.merged} libelle(s) rapproche(s)`
                  : ""}
              </div>
            </div>
          ))}
        </Card>
      )}

      {(result.merged?.length ?? 0) > 0 && (
        <Card title="Libelles rapproches">
          <p className="text-zinc-500 text-sm mb-4">
            Ces ecritures designent la meme entite : elles ont ete
            regroupees sous un seul nom.
          </p>

          {result.merged?.map((row, index) => (
            <div
              key={index}
              className="py-2 border-b border-zinc-100 text-sm"
            >
              <span className="text-zinc-500">{row.alias}</span>
              {" vers "}
              <span className="font-semibold">{row.canonical}</span>
            </div>
          ))}
        </Card>
      )}

      {(result.pending_merges?.length ?? 0) > 0 && (
        <Card title="Rapprochements a valider">
          <p className="text-zinc-500 text-sm mb-4">
            NOVA hesite : ajoutez la paire dans votre onglet
            Referentiel pour trancher.
          </p>

          {result.pending_merges?.map((pair, index) => (
            <div
              key={index}
              className="py-2 border-b border-zinc-100 text-sm"
            >
              <span className="font-semibold">{pair.alias}</span>
              {" ~ "}
              <span>{pair.canonical}</span>{" "}
              <span className="text-zinc-400">
                ({pair.ratio}
                {pair.blocked_by ? ` - ${pair.blocked_by}` : ""})
              </span>
            </div>
          ))}
        </Card>
      )}

      {(result.unreadable?.length ?? 0) > 0 && (
        <div className="bg-amber-50 border border-amber-200 rounded-3xl p-8">
          <h2 className="text-xl font-bold text-amber-800 mb-4">
            Documents non lisibles
          </h2>

          {result.unreadable?.map((doc, index) => (
            <div key={index} className="mb-4">
              <div className="font-semibold text-amber-900">
                {doc.name}
              </div>

              <div className="text-sm text-amber-800">
                {doc.reason} {doc.advice}
              </div>
            </div>
          ))}
        </div>
      )}

      {((result.sheets_skipped?.length ?? 0) > 0 ||
        result.excel_errors.length > 0) && (
        <details className="bg-white rounded-3xl p-8 shadow-sm">
          <summary className="font-bold cursor-pointer">
            Feuilles et documents ecartes
          </summary>

          <div className="mt-4 space-y-2 text-sm">
            {result.sheets_skipped?.map((sheet, index) => (
              <div
                key={`s-${index}`}
                className="py-2 border-b border-zinc-100"
              >
                <span className="font-medium">{sheet.name}</span>
                {" - "}
                <span className="text-zinc-500">{sheet.reason}</span>
              </div>
            ))}

            {result.excel_errors.map((message, index) => (
              <div
                key={`e-${index}`}
                className="py-2 border-b border-zinc-100 text-zinc-500"
              >
                {message}
              </div>
            ))}
          </div>
        </details>
      )}
    </div>
  );
}

function money(value: number) {
  return `${value.toLocaleString("fr-FR", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })} EUR`;
}

function Card({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  return (
    <div className="bg-white rounded-3xl p-8 shadow-sm">
      <h2 className="text-2xl font-bold mb-4">{title}</h2>

      {children}
    </div>
  );
}

function Row({
  label,
  value,
}: {
  label: string;
  value: string;
}) {
  return (
    <div className="flex justify-between py-3 border-b border-zinc-100">
      <span className="text-zinc-500">{label}</span>

      <span className="font-semibold">{value}</span>
    </div>
  );
}

function Stat({
  title,
  value,
}: {
  title: string;
  value: number;
}) {
  return (
    <div className="bg-white rounded-3xl p-6 shadow-sm">
      <div className="text-zinc-500 text-sm">{title}</div>

      <div className="text-3xl font-black mt-2">{value}</div>
    </div>
  );
}
