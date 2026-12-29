"""
Nature d'un document metier.

PROBLEME RESOLU : tous les documents d'un meme vault passaient par
le meme extracteur de tableaux. Une facture portant un total en
pied de page etait donc lue comme une LIGNE DE VENTE, et son
montant entrait dans le chiffre d'affaires. C'est ainsi qu'un
dossier fournisseur contenant des factures a produit un CA de
plusieurs milliards d'euros.

REGLE : avant toute extraction, NOVA decide de la nature du
document.

  VENTES      lignes de vente, alimentent le CA et les commissions
  TARIF       produits et prix, alimentent le catalogue seulement
  DEVIS       proposition commerciale, n'alimente aucun chiffre
  COMMANDE    piece de suivi, ne produit aucun chiffre
  LIVRAISON   piece de suivi, ne produit aucun chiffre
  PROFORMA    piece de suivi, ne produit aucun chiffre
  FACTURE     piece de suivi, ne produit aucun chiffre
  INCONNU     signale, jamais devine

BORNES DE REMONTEE, ET C'EST LA CORRECTION DU BLOCAGE :

  l'exploration ne remonte PAS au-dela du dossier des donnees.
  Une version precedente remontait jusqu'a la racine du disque et
testait chaque nom de dossier par inclusion : le dossier
"NO\u2026\u2026" ou "Roaming" pouvaient alors correspondre a un token
comme "ca" ou "bl", et l'analyse ne rendait plus la main.

  Desormais :

    - remontee limitee aux trois niveaux sous les donnees ;
    - correspondance EXACTE sur le nom de dossier, jamais par
      inclusion ;
    - les tokens de moins de quatre lettres ne sont acceptes que
      sur un nom de dossier rigoureusement identique.
"""

import re
import unicodedata
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple


class DocumentKindClassifier:

    VENTES = "ventes"
    TARIF = "tarif"
    DEVIS = "devis"
    COMMANDE = "commande"
    LIVRAISON = "livraison"
    PROFORMA = "proforma"
    FACTURE = "facture"
    INCONNU = "inconnu"

    #
    # Natures qui alimentent les chiffres commerciaux. Toutes les
    # autres sont conservees et indexees, sans jamais produire de
    # ligne de vente.
    #

    COMMERCIALES = (VENTES,)

    SUIVI = (
        DEVIS,
        COMMANDE,
        LIVRAISON,
        PROFORMA,
        FACTURE,
    )

    #
    # Profondeur maximale de remontee : le document, son dossier,
    # puis le dossier du fournisseur. Au-dela, on ne cherche plus.
    #

    MAX_PARENTS = 3

    #
    # Noms de dossiers reconnus. La comparaison est EXACTE.
    #

    FOLDERS: Dict[str, str] = {
        "tarifs": TARIF,
        "tarif": TARIF,
        "pricing": TARIF,
        "prix": TARIF,
        "grille tarifaire": TARIF,
        "bl": LIVRAISON,
        "bl signes": LIVRAISON,
        "bl signe": LIVRAISON,
        "bon de livraison": LIVRAISON,
        "bons de livraison": LIVRAISON,
        "livraison": LIVRAISON,
        "livraisons": LIVRAISON,
        "commande": COMMANDE,
        "commandes": COMMANDE,
        "devis": DEVIS,
        "offre": DEVIS,
        "offres": DEVIS,
        "offres de prix": DEVIS,
        "quote": DEVIS,
        "quotes": DEVIS,
        "bon de commande": COMMANDE,
        "bons de commande": COMMANDE,
        "proforma": PROFORMA,
        "pro forma": PROFORMA,
        "factures pro forma": PROFORMA,
        "facture": FACTURE,
        "factures": FACTURE,
        "facturation": FACTURE,
        "factures definitives": FACTURE,
        "ventes": VENTES,
        "vente": VENTES,
        "sales": VENTES,
        "chiffre d'affaires": VENTES,
        "commissions": VENTES,
    }

    #
    # Vocabulaire du contenu. Chaque expression est propre a une
    # piece : elle ne doit pas apparaitre dans une autre.
    #

    CONTENT: Dict[str, str] = {
        "devis": (
            "devis|offre de prix|offre commerciale|"
            "proposition commerciale|quotation|quote"
        ),
        "proforma": (
            "facture pro forma|facture proforma|"
            "pro forma|proforma"
        ),
        "commande": (
            "bon de commande|numero de commande|"
            "n° de commande|commande n|"
            "notre commande|votre commande"
        ),
        "livraison": (
            "bon de livraison|bordereau de livraison|"
            "bl n|n° de bl|date de livraison|"
            "livre conforme|recu le|colis"
        ),
        "facture": (
            "facture n|n° de facture|total ttc|"
            "montant ttc|echeance|a payer|"
            "reglement|virement"
        ),
        "tarif": (
            "tarif|prix unitaire|prix public|"
            "condition tarifaire|grille de prix|"
            "prix conseille|conditions de vente"
        ),
    }

    #
    # Noms de fichiers qui annoncent une nature.
    #

    NAME_PATTERNS: Dict[str, str] = {
        "proforma": (
            r"pro[\s_-]?forma|\bpf[\s_-]?\d"
        ),
        "devis": (
            r"\bdevis\b|\bquote\b|"
            r"offre[\s_-]?(?:de[\s_-]?)?prix"
        ),
        "commande": (
            r"\bbc[\s_-]?\d|bon[\s_-]?de[\s_-]?commande|"
            r"\bcmd[\s_-]?\d"
        ),
        "livraison": (
            r"\bbl[\s_-]?\d|bon[\s_-]?de[\s_-]?livraison|"
            r"bordereau"
        ),
        "facture": (
            r"\bfac[\s_-]?\d|facture|invoice|"
            r"\bft[\s_-]?\d"
        ),
        "tarif": (
            r"tarif|price[\s_-]?list|grille"
        ),
    }

    def _plain(self, text: str) -> str:

        """
        Minuscules sans accents : "Factures" et "factures" se
        reconnaissent pareil, "BL Signes" aussi.
        """

        raw = str(text or "").strip().lower()

        decomposed = unicodedata.normalize(
            "NFKD", raw
        )

        stripped = "".join(
            character
            for character in decomposed
            if not unicodedata.combining(character)
        )

        return re.sub(r"\s+", " ", stripped).strip()

    def _known(
        self,
        name: str,
    ) -> Optional[str]:

        """
        Nature annoncee par un nom de dossier, en correspondance
        EXACTE. Aucune inclusion : un dossier nomme "NOVA" ou
        "Roaming" ne doit jamais correspondre a "ca" ou "bl".
        """

        key = self._plain(name)

        if not key:

            return None

        return self.FOLDERS.get(key)

    #
    # --------------------------------------------------
    # Indices

    def _from_folder(
        self,
        path: Path,
        roots: Optional[List[Path]] = None,
    ) -> Optional[str]:

        """
        Nature annoncee par le dossier du document, puis par ses
        parents, SANS jamais remonter au-dela de la racine des
        donnees quand elle est connue.

        Le dossier le plus proche gagne :
        "Gouts/Factures/2026/a.pdf" donne FACTURE.
        """

        allowed: List[Path] = []

        if roots:

            for root in roots:

                try:

                    allowed.append(
                        root.resolve()
                    )

                except OSError:

                    continue

        depth = 0

        for parent in path.parents:

            if depth >= self.MAX_PARENTS:

                break

            depth += 1

            if allowed:

                try:

                    resolved = parent.resolve()

                except OSError:

                    continue

                if not any(
                    resolved == root
                    or root in resolved.parents
                    for root in allowed
                ):

                    break

            found = self._known(parent.name)

            if found:

                return found

        return None

    def _from_name(
        self,
        path: Path,
    ) -> Optional[str]:

        stem = self._plain(path.stem)

        if not stem.strip():

            return None

        for kind, pattern in self.NAME_PATTERNS.items():

            try:

                if re.search(pattern, stem):

                    return kind

            except re.error:

                continue

        return None

    def _from_content(
        self,
        content: str,
    ) -> Optional[str]:

        """
        Le contenu ne decide qu'en dernier recours. On compte les
        expressions de chaque nature et on retient la plus
        representee ; en cas d'egalite, aucune conclusion.
        """

        haystack = self._plain(content)[:20000]

        if not haystack.strip():

            return None

        scores: Dict[str, int] = {}

        for kind, expression in self.CONTENT.items():

            total = 0

            for token in expression.split("|"):

                token = token.strip()

                if not token:

                    continue

                total += len(
                    re.findall(
                        re.escape(token), haystack
                    )
                )

            if total:

                scores[kind] = total

        if not scores:

            return None

        best = max(scores.values())

        winners = [
            kind
            for kind, value in scores.items()
            if value == best
        ]

        if len(winners) != 1:

            return None

        return winners[0]

    #
    # --------------------------------------------------
    # Decision

    def classify(
        self,
        path: Path,
        content: str = "",
        sheet_kind: str = "",
        roles: Optional[List[str]] = None,
        roots: Optional[List[Path]] = None,
    ) -> Dict[str, Any]:

        """
        Nature du document, avec l'indice retenu. Le champ "source"
        dit pourquoi : l'utilisateur peut contester une decision
        plutot que de la subir.
        """

        folder = self._from_folder(path, roots)

        name = self._from_name(path)

        declared = (
            self._known(sheet_kind)
            if sheet_kind
            else None
        )

        for candidate, origin in (
            (folder, "dossier"),
            (declared, "feuille"),
            (name, "fichier"),
        ):

            if candidate:

                return {
                    "kind": candidate,
                    "source": origin,
                    "commercial": (
                        candidate
                        in self.COMMERCIALES
                    ),
                    "tracked": (
                        candidate in self.SUIVI
                    ),
                }

        content_kind = self._from_content(content)

        if (
            content_kind == self.FACTURE
            and roles
            and {"revenue", "commission"}.intersection(roles)
        ):
            normalized = self._plain(content)
            explicit_invoice = any(
                marker in normalized
                for marker in (
                    "facture n",
                    "n° de facture",
                    "n de facture",
                    "total ttc",
                    "montant ttc",
                    "a payer",
                )
            )
            if not explicit_invoice:
                content_kind = None

        if content_kind:

            return {
                "kind": content_kind,
                "source": "contenu",
                "commercial": (
                    content_kind
                    in self.COMMERCIALES
                ),
                "tracked": (
                    content_kind in self.SUIVI
                ),
            }

        #
        # Aucun indice textuel. Un classeur dont les colonnes
        # portent un montant ou une commission reste une source de
        # ventes plausible ; tout le reste est INCONNU et signale.
        #

        if roles:

            joined = set(roles)

            if (
                "revenue" in joined
                or "commission" in joined
            ):

                return {
                    "kind": self.VENTES,
                    "source": "colonnes",
                    "commercial": True,
                    "tracked": False,
                }

        return {
            "kind": self.INCONNU,
            "source": "aucun",
            "commercial": False,
            "tracked": False,
        }
