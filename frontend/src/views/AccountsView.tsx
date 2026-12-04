import { useEffect, useState } from "react";
import { open } from "@tauri-apps/plugin-dialog";

import type {
  AccountState,
  MessagesResult,
  Rules,
} from "../types/accounts";

import {
  getAccounts,
  getMessages,
  getRules,
  importPath,
  saveRules,
} from "../services/accountsService";

export default function AccountsView() {
  const [state, setState] = useState<AccountState | null>(null);
  const [messages, setMessages] = useState<MessagesResult | null>(null);
  const [rules, setRules] = useState<Rules | null>(null);
  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);

  async function refresh() {
    setState(await getAccounts());
    setMessages(await getMessages());
    setRules(await getRules());
  }

  useEffect(() => {
    refresh().catch((cause) =>
      setStatus(cause instanceof Error ? cause.message : "Erreur"),
    );
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function pickAndImport(kind: "mailbox" | "document") {
    setBusy(true);
    setStatus("");

    try {
      const selected = await open({
        directory: false,
        multiple: false,
      });

      if (typeof selected !== "string") {
        setStatus("Aucun fichier choisi.");
        return;
      }

      const outcome = await importPath(selected, kind);

      setStatus(outcome.message);

      await refresh();
    } catch (cause) {
      setStatus(
        cause instanceof Error ? cause.message : "Import impossible.",
      );
    } finally {
      setBusy(false);
    }
  }

  async function pickFolderThenImport() {
    setBusy(true);
    setStatus("");

    try {
      const selected = await open({
        directory: true,
        multiple: false,
      });

      if (typeof selected !== "string") {
        setStatus("Aucun dossier choisi.");
        return;
      }

      const outcome = await importPath(selected, "supplier");

      setStatus(outcome.message);

      await refresh();
    } catch (cause) {
      setStatus(
        cause instanceof Error ? cause.message : "Import impossible.",
      );
    } finally {
      setBusy(false);
    }
  }

  async function persist(next: Rules) {
    setRules(next);
    await saveRules(next);
    await refresh();
  }

  if (!state || !rules) {
    return (
      <Card title="Comptes">
        {status || "Chargement..."}
      </Card>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="bg-gradient-to-r from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-10 shadow-2xl">
        <h1 className="text-5xl font-black">Comptes</h1>

        <p className="text-zinc-300 mt-3">
          Branchez vos messages et votre agenda. NOVA range ses données
          lui-même : vous n'avez aucun dossier à gérer.
        </p>
      </div>

      <Card title="Intégrer vos messages">
        <p className="text-zinc-600 mb-5">
          Choisissez un export de votre boîte mail (fichier .mbox, .eml, ou
          un .txt). NOVA le récupère, le trie et repère les urgences.
        </p>

        <div className="flex flex-wrap gap-3">
          <button
            onClick={() => pickAndImport("mailbox")}
            disabled={busy}
            className="px-6 py-4 rounded-2xl bg-blue-600 text-white hover:bg-blue-700 transition disabled:opacity-50"
          >
            {busy ? "Import en cours..." : "Choisir un fichier de messages"}
          </button>

          <button
            onClick={pickFolderThenImport}
            disabled={busy}
            className="px-6 py-4 rounded-2xl bg-zinc-900 text-white hover:bg-zinc-800 transition disabled:opacity-50"
          >
            Importer un dossier fournisseur
          </button>
        </div>

        <div
          className={`mt-6 rounded-2xl p-5 border ${
            state.mailbox.usable
              ? "bg-green-50 border-green-200 text-green-800"
              : "bg-amber-50 border-amber-200 text-amber-800"
          }`}
        >
          {state.mailbox.message}
        </div>

        {status && (
          <div className="mt-4 text-sm text-zinc-500">{status}</div>
        )}
      </Card>

      {messages && messages.total > 0 && (
        <Card title="Vos messages">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
            <Tile title="Messages" value={messages.total} />
            <Tile title="Professionnels" value={messages.professional} />
            <Tile title="Personnels" value={messages.personal} />
            <Tile title="Urgents" value={messages.urgent.length} urgent />
          </div>

          {messages.urgent.length > 0 && (
            <div>
              <h3 className="font-bold mb-3">Urgences à traiter</h3>

              {messages.urgent.slice(0, 8).map((mail, index) => (
                <div
                  key={index}
                  className="border-l-4 border-l-red-500 bg-red-50 rounded-xl p-4 mb-3"
                >
                  <div className="font-semibold">{mail.subject}</div>

                  <div className="text-sm text-zinc-600">
                    {mail.from} {mail.date ? `— ${mail.date}` : ""}
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>
      )}

      <Card title="Vos règles de tri">
        <p className="text-zinc-600 mb-5">
          Déclarez vos domaines professionnels et personnels, séparés par une
          virgule. NOVA applique vos règles : il ne devine jamais.
        </p>

        <Field
          label="Domaines professionnels"
          value={rules.domains_pro}
          placeholder="gsa88.fr, drink-eat.fr"
          onSave={(value) =>
            persist({ ...rules, domains_pro: value })
          }
        />

        <Field
          label="Domaines personnels"
          value={rules.domains_perso}
          placeholder="gmail.com, orange.fr"
          onSave={(value) =>
            persist({ ...rules, domains_perso: value })
          }
        />

        <Field
          label="Adresses toujours professionnelles"
          value={rules.known_pro}
          placeholder="prenom.nom@fournisseur.fr"
          onSave={(value) =>
            persist({ ...rules, known_pro: value })
          }
        />

        <Field
          label="Mots qui rendent un message urgent"
          value={rules.urgent_words}
          placeholder="urgent, relance, rupture"
          onSave={(value) =>
            persist({ ...rules, urgent_words: value })
          }
        />
      </Card>

      <Card title="Connecter un compte (connexion sécurisée)">
        <p className="text-zinc-600 mb-5">
          Vous serez redirigé vers votre fournisseur pour autoriser NOVA. Votre
          mot de passe n'est jamais transmis.
        </p>

        {state.providers.map((provider) => (
          <div
            key={provider.id}
            className="flex flex-wrap items-center justify-between gap-3 py-4 border-b border-zinc-100"
          >
            <div>
              <div className="font-semibold">{provider.name}</div>

              <div className="text-sm text-zinc-500">
                {provider.kind === "mail" ? "Messages" : "Agenda"} —{" "}
                {provider.state}
              </div>

              {!provider.configured && (
                <div className="text-xs text-zinc-400 mt-1">
                  {provider.how_to}
                </div>
              )}
            </div>

            <button
              disabled={!provider.configured}
              className={`px-5 py-3 rounded-2xl transition ${
                provider.configured
                  ? "bg-blue-600 text-white hover:bg-blue-700"
                  : "bg-zinc-100 text-zinc-400 cursor-not-allowed"
              }`}
            >
              {provider.connected ? "Connecté" : "Connecter"}
            </button>
          </div>
        ))}

        <p className="text-sm text-zinc-500 mt-6">{state.note}</p>
      </Card>
    </div>
  );
}

function Field({
  label,
  value,
  placeholder,
  onSave,
}: {
  label: string;
  value: string[];
  placeholder: string;
  onSave: (next: string[]) => void;
}) {
  const [draft, setDraft] = useState(value.join(", "));

  return (
    <div className="mb-5">
      <label className="block text-sm font-semibold mb-2">{label}</label>

      <div className="flex gap-3">
        <input
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          placeholder={placeholder}
          className="flex-1 border border-zinc-300 rounded-2xl px-4 py-3"
        />

        <button
          onClick={() =>
            onSave(
              draft
                .split(",")
                .map((item) => item.trim())
                .filter(Boolean),
            )
          }
          className="px-5 py-3 rounded-2xl bg-zinc-900 text-white hover:bg-zinc-800 transition"
        >
          Enregistrer
        </button>
      </div>
    </div>
  );
}

function Tile({
  title,
  value,
  urgent,
}: {
  title: string;
  value: number;
  urgent?: boolean;
}) {
  return (
    <div className={`rounded-2xl p-4 ${urgent ? "bg-red-50" : "bg-zinc-50"}`}>
      <div className="text-xs uppercase text-zinc-500 mb-1">{title}</div>

      <div className={`text-2xl font-black ${urgent ? "text-red-700" : ""}`}>
        {value}
      </div>
    </div>
  );
}

function Card({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <div className="bg-white rounded-3xl p-8 shadow-sm">
      <h2 className="text-2xl font-bold mb-4">{title}</h2>
      {children}
    </div>
  );
}
