import { AlertTriangle, Circle } from "lucide-react";
import type { ReactNode } from "react";

const REQUIRED_BEFORE_SALE = [
  "Confirmer le statut juridique du vendeur, son adresse professionnelle, son numéro SIREN/SIRET et, le cas échéant, son immatriculation et son numéro de TVA.",
  "Désigner l’éditeur responsable, le directeur de publication si un service de communication en ligne est proposé, et le prestataire d’hébergement avec ses coordonnées.",
  "Arrêter le périmètre de la licence : utilisateurs et postes autorisés, durée, territoire, prix, mises à jour, maintenance, assistance, modifications, sauvegardes et fin de licence.",
  "Réaliser l’inventaire des droits sur le code et les contributions, ainsi que des licences des dépendances Python, JavaScript, Rust, icônes, polices, modèles IA et autres contenus tiers.",
  "Décrire précisément les traitements de données, les accès du vendeur en support, les services cloud et sous-traitants, les lieux d’hébergement, les durées de conservation et les transferts hors EEE.",
  "Préparer les documents contractuels et RGPD applicables, notamment les conditions de licence, la politique de confidentialité et, si nécessaire, un accord de sous-traitance.",
  "Faire vérifier les obligations concernant les fonctionnalités d’IA, la sécurité, les droits des consommateurs si la vente leur est ouverte, et les garanties ou limites de responsabilité autorisées.",
  "Effectuer avant livraison un audit de sécurité, retirer les secrets et comptes de développement, documenter les sauvegardes/restaurations et convenir de la remise ou de la suppression des données de démonstration.",
];

function NoteSection({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  return (
    <section className="rounded-2xl border border-zinc-200 bg-white p-5 space-y-3">
      <h3 className="text-lg font-semibold">{title}</h3>
      <div className="space-y-2 text-sm leading-6 text-zinc-700">{children}</div>
    </section>
  );
}

export default function LegalNoticeView() {
  return (
    <div className="mx-auto max-w-5xl space-y-5">
      <header className="rounded-2xl border border-amber-300 bg-amber-50 p-5 text-amber-950">
        <div className="flex items-start gap-3">
          <AlertTriangle className="mt-1 shrink-0" size={20} aria-hidden="true" />
          <div className="space-y-2">
            <h2 className="text-lg font-semibold">Projet préparatoire — ne constitue pas un contrat</h2>
            <p className="text-sm leading-6">
              Cette note décrit les informations actuellement connues et les points à compléter
              pour une commercialisation par licence en France et dans l’Union européenne.
              Elle ne garantit pas une protection totale, ne remplace pas un audit ni un avis
              juridique, et ne doit pas être présentée comme des conditions définitives de vente.
              Les règles applicables dépendent notamment du statut des parties et de l’usage réel.
            </p>
          </div>
        </div>
      </header>

      <NoteSection title="1. Identification — informations fournies, à confirmer">
        <p><strong>Application :</strong> NOVA Brain.</p>
        <p><strong>Vendeur / concédant envisagé :</strong> Jérôme Spaeth.</p>
        <p><strong>Adresse e-mail de contact :</strong> À COMPLÉTER.</p>
        <p><strong>Territoire visé :</strong> France et Union européenne.</p>
        <p><strong>Forme de commercialisation envisagée :</strong> licence d’utilisation, installation chez le client.</p>
        <p><strong>Statut juridique et forme de l’activité :</strong> À COMPLÉTER.</p>
        <p><strong>Adresse professionnelle et coordonnées requises :</strong> À COMPLÉTER.</p>
        <p><strong>Numéro SIREN/SIRET, registre d’immatriculation et TVA, si applicables :</strong> À COMPLÉTER.</p>
        <p><strong>Éditeur juridiquement responsable et directeur de publication, si applicable :</strong> À CONFIRMER.</p>
        <p><strong>Hébergeur et coordonnées de l’hébergeur :</strong> À DÉCIDER ET COMPLÉTER. Le modèle d’installation client est envisagé, mais l’hébergement des fonctions distantes n’est pas arrêté.</p>
      </NoteSection>

      <NoteSection title="2. Description et limites du logiciel">
        <p>
          NOVA Brain est une application d’aide à la lecture de documents et à l’analyse
          commerciale, avec des fonctions de veille et des fonctions assistées par IA.
          Les résultats dépendent des documents fournis, des sources accessibles, des
          réglages et des services configurés.
        </p>
        <p>
          Les extractions, classements, traductions, rapprochements et analyses peuvent
          être incomplets ou inexacts. Ils doivent être vérifiés par un utilisateur avant
          toute décision commerciale, comptable, financière ou juridique. Le logiciel
          ne remplace pas un professionnel qualifié et ne garantit ni résultat commercial,
          ni disponibilité continue, ni compatibilité avec tout document ou environnement.
        </p>
        <p>
          Cette description ne constitue pas une garantie contractuelle. Les performances
          attendues, critères d’acceptation, prérequis, maintenance, mises à jour et
          garanties éventuelles sont à définir dans le contrat de licence.
        </p>
      </NoteSection>

      <NoteSection title="3. Installation, données et services distants — état à confirmer">
        <p>
          Le mode local Windows utilise le dossier de données de l’utilisateur, notamment
          <code className="mx-1 rounded bg-zinc-100 px-1">%APPDATA%\NOVA</code>.
          Des documents et exports de messagerie peuvent y être importés. Le client devra
          maîtriser les accès au poste, les sauvegardes, la conservation et la suppression
          des données.
        </p>
        <p>
          La veille interroge des flux RSS de médias tiers. Les titres, extraits et liens
          restent soumis aux droits et conditions de leurs éditeurs ; l’accès à un flux ne
          confère pas un droit de republication ou de redistribution de son contenu.
        </p>
        <p>
          La traduction locale des articles non français utilise un moteur Ollama configuré
          sur la machine. Les documents cloud sont une fonction distincte du mode local :
          le code contient une interface de stockage utilisant Supabase et une passerelle
          cloud. Le fournisseur d’hébergement, la région, les sous-traitants, les durées
          de conservation et les conditions d’activation de ces services restent à décider.
          Ne pas activer ni commercialiser le cloud avant d’avoir vérifié et documenté ces
          éléments. La passerelle actuelle indique que l’espace métier et les analyses
          commerciales cloud ne sont pas déployés.
        </p>
        <p>
          Avant la vente, cartographier chaque flux de données réel, y compris les mises à
          jour, journaux, assistance à distance, authentification, stockage, traduction et
          appels réseau. Ne pas promettre « aucune transmission » ou « sécurité totale »
          sans audit technique et preuve à l’appui.
        </p>
      </NoteSection>

      <NoteSection title="4. Données personnelles et responsabilités RGPD">
        <p>
          L’installation chez le client ne suffit pas à déterminer les rôles RGPD. Le
          client peut être responsable de traitement pour les données qu’il importe ;
          le vendeur peut avoir ses propres traitements (contrat, facturation, assistance,
          sécurité ou télémétrie) et pourrait devenir sous-traitant selon les accès et
          services effectivement fournis. Les rôles doivent être établis traitement par
          traitement, sans les attribuer de façon générale dans cette note.
        </p>
        <p>
          À documenter avant la vente : catégories de données et de personnes, finalités,
          bases légales, destinataires, durées de conservation, mesures de sécurité,
          modalités d’exercice des droits, contact de confidentialité, gestion des
          violations et éventuels transferts hors Espace économique européen. Si le vendeur
          traite des données pour le compte du client, vérifier la nécessité d’un accord
          conforme à l’article 28 du RGPD.
        </p>
        <p>
          Ne pas importer de données personnelles ou confidentielles dans une démonstration
          ou un outil d’IA avant d’avoir vérifié les autorisations, les réglages et le flux
          de traitement concernés.
        </p>
      </NoteSection>

      <NoteSection title="5. Licence, propriété intellectuelle et composants tiers">
        <p>
          Cette note n’accorde aucun droit sur le logiciel. Le périmètre des droits que le
          vendeur peut concéder doit être vérifié avant toute promesse d’exclusivité ou de
          cession. Le dépôt ne contient pas de déclaration générale de licence propre à
          NOVA Brain ; cela ne suffit ni à établir la titularité des droits, ni à déterminer
          les obligations de redistribution.
        </p>
        <p>
          Établir la chaîne de titularité du code, des contributions de tiers et des
          éléments graphiques, puis inventorier les licences des dépendances et modèles
          utilisés. Préciser dans un contrat distinct les droits d’usage, les limites,
          les composants tiers, les mises à jour, la maintenance et les conditions de fin
          de licence.
        </p>
      </NoteSection>

      <NoteSection title="6. Conditions de vente, garanties et responsabilité">
        <p>
          À faire rédiger et négocier : prix et paiement, durée, périmètre de la licence,
          livraison et réception, assistance, maintenance, mises à jour, sécurité,
          sauvegarde et restitution des données, résiliation, garanties, responsabilités,
          réclamations, droit applicable et juridiction compétente.
        </p>
        <p>
          Aucune clause ne doit prétendre supprimer les droits impératifs applicables,
          notamment ceux éventuellement dus aux consommateurs ou les obligations légales
          qui ne peuvent être écartées. Les règles diffèrent selon que l’acheteur est
          professionnel ou consommateur. Les exclusions et plafonds de responsabilité
          doivent être vérifiés par un avocat en fonction du contrat et du droit applicable.
        </p>
      </NoteSection>

      <NoteSection title="7. Liste de vérification avant toute commercialisation">
        <ul className="space-y-3">
          {REQUIRED_BEFORE_SALE.map((item) => (
            <li key={item} className="flex items-start gap-2">
              <Circle className="mt-1 shrink-0 text-amber-600" size={16} aria-hidden="true" />
              <span>{item}</span>
            </li>
          ))}
        </ul>
        <p className="pt-2 font-medium">
          Faire relire les mentions, la licence, la politique de confidentialité et les
          annexes techniques par un avocat compétent en droit du logiciel, propriété
          intellectuelle et protection des données en France/UE avant publication ou signature.
        </p>
      </NoteSection>
    </div>
  );
}
