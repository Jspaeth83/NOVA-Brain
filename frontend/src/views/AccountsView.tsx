import { useEffect, useRef, useState } from "react";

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

import { tauriAvailable } from "../services/filesService";

/*
 * Comptes.
 *
 * DEUX FACONS D'IMPORTER, ET LE CHOIX EST AUTOMATIQUE :
 *
 *   - dans l'application de bureau, la boite de dialogue Tauri
 *     choisit un fichier ou un dossier, et NOVA le range ;
 *   - dans un navigateur, Tauri n'existe pas : on retombe sur le
 *     selecteur du systeme.
 *
 * C'ETAIT LE DEFAUT : les boutons appelaient Tauri sans verifier
 * qu'il soit la. L'appel echouait, et le message partait dans un
 * catch que personne ne voyait — d'ou l'impression que rien ne
 * repondait.
 *
 * CE QUI A ETE RETIRE : le bouton "Connecter" des fournisseurs.
 * Il n'avait aucun gestionnaire de clic et restait grise tant
 * qu'aucun identifiant n'etait configure : un bouton qui ne fait
 * rien est pire que pas de bouton. La connexion par autorisation
 * n'est pas branchee, l'interface le dit au lieu de le simuler.
 *
 * LES REGLES SONT PERSISTANTES : chaque champ enregistre la
 * valeur saisie, et l'etat se recharge apres coup.
 *
 * LE SELECTEUR DE DOSSIER : `webkitdirectory` n'est pas dans le
 * typage standard de React, mais TypeScript le connait assez pour
 * refuser un @ts-expect-error pose dessus — la directive n'aurait
 * rien a masquer et deviendrait elle-meme l'erreur. On passe donc
 * par un objet d'accessoires typus, qui donne le meme resultat
 * sans directive.
 */

type Kind = "mailbox" | "supplier";

/*
 * Attribut non standard suivi par les navigateurs Chromium pour
 * choisir un dossier entier. Isole ici pour que le reste du JSX
 * ne porte aucune exception de typage.
 */
const FOLDER_PICKER: Record<string, string> = {
  webkitdirectory: "",
};

export default function AccountsView() {
  const [state, setState] = useState<AccountState | null>(null);
  const [messages, setMessages] = useState<MessagesResult | null>(null);
  const [rules, setRules] = useState<Rules | null>(null);
  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);

  const fileRef = useRef<HTMLInputElement>(null);
  const folderRef = useRef<HTMLInputElement>(null);
  const pending = useRef<Kind>("mailbox");

  async function refresh() {
    try {
      const [accountValue, messageValue, ruleValue] =
        await Promise.all([
          getAccounts(),
          getMessages(),
          getRules(),
        ]);

      setState(accountValue);
      setMessages(messageValue);
      setRules(ruleValue);
    } catch (cause) {
      setStatus(
        cause instanceof Error
          ? cause.message
          : "Comptes indisponibles.",
      );
    }
  }

  useEffect(() => {
    refresh();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  /*
   * Import d'un chemin, quelle que soit la facon dont il a ete
   * choisi.
   */
  async function run(path: string, kind: Kind) {
    setBusy(true);
    setStatus("Import en cours...");

    try {
      const outcome = await importPath(path, kind);

      setStatus(outcome.message);

      await refresh();
    } catch (cause) {
      setStatus(
        cause instanceof Error
          ? cause.message
          : "Import impossible.",
      );
    } finally {
      setBusy(false);
    }
  }

  /*
   * Le geste d'import, selon l'endroit ou NOVA tourne.
   */
  async function pick(kind: Kind) {
    setStatus("");

    if (tauriAvailable()) {
      try {
        const dialog = await import(
          "@tauri-apps/plugin-dialog"
        );

        const selected = await dialog.open({
          directory: kind === "supplier",
          multiple: false,
        });

        if (typeof selected !== "string") {
          setStatus("Aucun element choisi.");
          return;
        }

        await run(selected, kind);

        return;
      } catch (cause) {
        setStatus(
          cause instanceof Error
            ? cause.message
            : "Selection impossible.",
        );

        return;
      }
    }

    /*
     * Navigateur : on ouvre le selecteur du systeme. Le navigateur
     * ne donne pas le chemin reel du fichier — il en fournit une
     * copie. On previent donc l'utilisateur, plutot que d'envoyer
     * au backend un chemin qui n'existe pas chez lui.
     */

    pending.current = kind;

    if (kind === "supplier") {
      folderRef.current?.click();
    } else {
      fileRef.current?.click();
    }

    setStatus(
      "Dans le navigateur, le selecteur ne transmet pas " +
        "l'emplacement du fichier. L'import direct passe par " +
        "l'application de bureau ; ici, deposez vos documents " +
        "dans le dossier documents de NOVA.",
    );
  }

  async function onFiles(
    event: React.ChangeEvent<HTMLInputElement>,
  ) {
    const list = event.target.files;

    if (!list || list.length === 0) {
      return;
    }

    const first = list[0] as File & { path?: string };

    if (first.path) {
      await run(first.path, pending.current);

      return;
    }

    setStatus(
      `${list.length} fichier(s) selectionne(s). Le ` +
        "navigateur ne transmet pas leur emplacement : " +
        "utilisez l'application de bureau pour un import " +
        "direct.",
    );

    event.target.value = "";
  }

  async function persist(next: Rules) {
    setRules(next);
    setStatus("");

    try {
      await saveRules(next);

      setStatus("Regles enregistrees.");

      await refresh();
    } catch (cause) {
      setStatus(
        cause instanceof Error
          ? cause.message
          : "Enregistrement impossible.",
      );
    }
  }

  if (!state || !rules) {
    return (
      <div className="nova-empty">
        {status || "Chargement des comptes..."}
      </div>
    );
  }

  return (
    <div className="nova-accounts">
      <p className="nova-lead-text">
        NOVA range ses donnees lui-meme : vous choisissez un
        fichier ou un dossier, il s'occupe du reste.
      </p>

      <section className="nova-orders-section">
        <h2>Integrer vos messages</h2>

        <p className="nova-mode-help">
          Choisissez un export de votre boite mail. NOVA le
          recupere, le trie et repere les urgences.
        </p>

        <div className="nova-import-actions">
          <button
            className="nova-ghost"
            onClick={() => pick("mailbox")}
            disabled={busy}
          >
            {busy
              ? "Import en cours..."
              : "Choisir un fichier de messages"}
          </button>

          <button
            className="nova-ghost"
            onClick={() => pick("supplier")}
            disabled={busy}
          >
            Importer un dossier fournisseur
          </button>
        </div>

        <input
          ref={fileRef}
          type="file"
          hidden
          accept=".mbox,.eml,.txt,.csv,.xlsx,.pdf,.docx"
          onChange={onFiles}
        />

        <input
          ref={folderRef}
          type="file"
          hidden
          multiple
          {...FOLDER_PICKER}
          onChange={onFiles}
        />

        <p
          className={
            state.mailbox.usable
              ? "nova-status"
              : "nova-mode-help"
          }
        >
          {state.mailbox.message}
        </p>

        {status && (
          <div className="nova-status">{status}</div>
        )}
      </section>

      {messages && messages.total > 0 && (
        <section className="nova-orders-section">
          <h2>Vos messages</h2>

          <div className="nova-know-grid">
            <Tile label="Messages" value={messages.total} />

            <Tile
              label="Professionnels"
              value={messages.professional}
            />

            <Tile
              label="Personnels"
              value={messages.personal}
            />

            <Tile
              label="Urgents"
              value={messages.urgent.length}
              urgent
            />
          </div>

          {messages.urgent.length > 0 && (
            <>
              <h2>Urgences a traiter</h2>

              {messages.urgent.slice(0, 8).map((mail, index) => (
                <article key={index} className="nova-signal is-own">
                  <h3 className="nova-signal-title">
                    {mail.subject || "(sans objet)"}
                  </h3>

                  <p className="nova-signal-summary">
                    {mail.from}
                    {mail.date ? ` - ${mail.date}` : ""}
                  </p>
                </article>
              ))}
            </>
          )}
        </section>
      )}

      <section className="nova-orders-section">
        <h2>Vos regles de tri</h2>

        <p className="nova-mode-help">
          Declarez vos domaines professionnels et personnels,
          separes par une virgule. NOVA applique vos regles : il
          ne devine jamais.
        </p>

        <RuleField
          label="Domaines professionnels"
          value={rules.domains_pro}
          placeholder="gsa88.fr, drink-eat.fr"
          onSave={(value) =>
            persist({ ...rules, domains_pro: value })
          }
        />

        <RuleField
          label="Domaines personnels"
          value={rules.domains_perso}
          placeholder="gmail.com, orange.fr"
          onSave={(value) =>
            persist({ ...rules, domains_perso: value })
          }
        />

        <RuleField
          label="Adresses toujours professionnelles"
          value={rules.known_pro}
          placeholder="prenom.nom@fournisseur.fr"
          onSave={(value) =>
            persist({ ...rules, known_pro: value })
          }
        />

        <RuleField
          label="Mots qui rendent un message urgent"
          value={rules.urgent_words}
          placeholder="urgent, relance, rupture"
          onSave={(value) =>
            persist({ ...rules, urgent_words: value })
          }
        />
      </section>

      <section className="nova-orders-section">
        <h2>Comptes connectes</h2>

        <p className="nova-mode-help">
          La connexion par autorisation chez votre fournisseur
          demande des identifiants d'application, que vous seul
          pouvez creer. Tant qu'ils ne sont pas renseignes, NOVA
          n'affiche aucun bouton : il ne propose pas un geste
          qu'il ne peut pas tenir.
        </p>

        {state.providers.map((provider) => (
          <div key={provider.id} className="nova-signal">
            <div className="nova-signal-meta">
              <span className="nova-signal-source">
                {provider.name}
              </span>

              <span>
                {provider.kind === "mail"
                  ? "Messages"
                  : "Agenda"}
              </span>

              <span
                className={
                  provider.connected
                    ? "nova-tag"
                    : "nova-mode-help"
                }
              >
                {provider.state}
              </span>
            </div>

            {!provider.configured && (
              <p className="nova-mode-help">
                {provider.how_to}
              </p>
            )}
          </div>
        ))}

        <p className="nova-mode-help">{state.note}</p>
      </section>
    </div>
  );
}

function RuleField({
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
    <label className="nova-field">
      <span className="nova-field-label">{label}</span>

      <div className="nova-import-actions">
        <input
          className="nova-field-input"
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          placeholder={placeholder}
        />

        <button
          className="nova-ghost"
          onClick={() =>
            onSave(
              draft
                .split(",")
                .map((item) => item.trim())
                .filter(Boolean),
            )
          }
        >
          Enregistrer
        </button>
      </div>
    </label>
  );
}

function Tile({
  label,
  value,
  urgent,
}: {
  label: string;
  value: number;
  urgent?: boolean;
}) {
  return (
    <article
      className={
        urgent ? "nova-know-card is-alert" : "nova-know-card"
      }
    >
      <span className="nova-know-label">{label}</span>

      <span className="nova-know-value">
        {value.toLocaleString("fr-FR")}
      </span>
    </article>
  );
}
