import { useEffect, useState } from "react";

import type {
  AccountState,
  MessagesResult,
} from "../types/accounts";

import {
  getAccounts,
  getMessages,
} from "../services/accountsService";

export default function AccountsView() {
  const [state, setState] = useState<AccountState | null>(null);
  const [messages, setMessages] = useState<MessagesResult | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    getAccounts()
      .then((value) => active && setState(value))
      .catch((cause) =>
        active &&
        setError(cause instanceof Error ? cause.message : "Erreur"),
      );

    getMessages()
      .then((value) => active && setMessages(value))
      .catch(() => undefined);

    return () => {
      active = false;
    };
  }, []);

  if (error) {
    return (
      <Card title="Comptes">
        <div className="text-red-500">{error}</div>
      </Card>
    );
  }

  if (!state) {
    return <Card title="Comptes">Chargement...</Card>;
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="bg-gradient-to-r from-zinc-900 via-slate-900 to-blue-950 text-white rounded-3xl p-10 shadow-2xl">
        <h1 className="text-5xl font-black">Comptes</h1>

        <p className="text-zinc-300 mt-3">
          Branchez vos boîtes mail et votre agenda. NOVA ne stocke jamais un
          mot de passe.
        </p>
      </div>

      <Card title="La voie la plus simple : déposer un export">
        <p className="text-zinc-600 mb-4">
          Aucune autorisation, aucun identifiant. Déposez un export de votre
          boîte dans le dossier indiqué, et NOVA trie vos messages selon vos
          règles.
        </p>

        <div className="bg-zinc-950 text-zinc-100 rounded-2xl p-5 text-sm font-mono mb-4">
          {state.mailbox.path ?? "vault\\Mailbox"}
        </div>

        <div
          className={`rounded-2xl p-5 border ${
            state.mailbox.usable
              ? "bg-green-50 border-green-200 text-green-800"
              : "bg-amber-50 border-amber-200 text-amber-800"
          }`}
        >
          {state.mailbox.message}
        </div>

        {state.mailbox.names && state.mailbox.names.length > 0 && (
          <div className="mt-4 text-sm text-zinc-600">
            {state.mailbox.names.join(", ")}
          </div>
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

          <p className="text-sm text-zinc-500 mt-6">{messages.note}</p>
        </Card>
      )}

      <Card title="Connecter un compte (connexion sécurisée)">
        <p className="text-zinc-600 mb-5">
          Vous serez redirigé vers votre fournisseur pour autoriser NOVA. Votre
          mot de passe n'est jamais transmis à NOVA.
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

              {provider.state === "identifiants a configurer" && (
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
