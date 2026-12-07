"""
Nature d'un document metier.

PROBLEME RESOLU : tous les documents d'un meme vault passaient par
le meme extracteur de tableaux. Une facture portant un total en
pied de page etait donc lue comme une LIGNE DE VENTE, et son
montant entrait dans le chiffre d'affaires. C'est ainsi qu'un
dossier fournisseur contenant des factures a produit un CA de
plusieurs milliards d'euros.

REGLE : avant toute extraction, NOVA decide de la nature du
document. Chaque nature a son traitement.

  VENTES      lignes de vente, alimentent le CA et les commissions
  TARIF       produits et prix, alimentent le catalogue seulement
  COMMANDE    piece de suivi, ne produit aucun chiffre
  LIVRAISON   piece de suivi, ne produit aucun chiffre
  PROFORMA    piece de suivi, ne produit aucun chiffre
  FACTURE     piece de suivi, ne produit aucun chiffre
  INCONNU     signale, jamais devine

INDICES, par ordre de fiabilite :

  1. le SOUS-DOSSIER, quand il nomme la nature ("Tarifs", "BL
     Signes", "Factures", "Commande") ;
  2. le NOM DU FICHIER, qui porte souvent le type et le numero ;
  3. le CONTENU : vocabulaire propre a chaque piece.

L'indice du contenu ne sert QUE si les deux premiers sont muets.
Un fichier range dans "Factures" est une facture, meme si son
contenu parle de livraison.
"""

import re
import unicodedata
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List
from typing import Optional


class DocumentKindClassifier:

    VENTES = "ventes"
    TARIF = "tarif"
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
        COMMANDE,
        LIVRAISON,
        PROFORMA,
        FACTURE,
    )

    #
    # Dossiers et mots de dossier
    #

    FOLDERS: Dict[str, str] = {
        "tarifs": TARIF,
        "tarif": TARIF,
        "pricing": TARIF,
        "prix": TARIF,
        "bl": LIVRAISON,
        "bl signes": LIVRAISON,
        "bons de livraison": LIVRAISON,
        "bon de livraison": LIVRAISON,
        "livraison": LIVRAISON,
        "livraisons": LIVRAISON,
        "commande": COMMANDE,
        "commandes": COMMANDE,
        "bon de commande": COMMANDE,
        "bons de commande": COMMANDE,
        "proforma": PROFORMA,
        "pro forma": PROFORMA,
        "facture": FACTURE,
        "factures": FACTURE,
        "facturation": FACTURE,
        "ventes": VENTES,
        "vente": VENTES,
        "sales": VENTES,
        "ca": VENTES,
        "chiffre d'affaires": VENTES,
        "commissions": VENTES,
    }

    #
    # Vocabulaire du contenu. Chaque expression est propre a une
    # piece : elle ne doit pas apparaitre dans une autre.
    #

    CONTENT: Dict[str, str] = {
        "proforma": (
            "facture pro forma|facture proforma|"
            "pro forma|proforma|devis|"
            "offre de prix|offre commerciale"
        ),
        "commande": (
            "bon de commande|numero de commande|"
            "n° de commande|commande n|date de commande|"
            "notre commande|votre commande"
        ),
        "livraison": (
            "bon de livraison|bordereau de livraison|"
            "bl n|n° de bl|date de livraison|"
            "livre conforme|recu le|colis"
        ),
        "facture": (
            "facture|facture n|n° de facture|"
            "total ttc|montant ttc|echeance|"
            "a payer|reglement|virement|"
            "tva|ht|ttc"
        ),
        "tarif": (
            "tarif|prix unitaire|prix public|"
            "condition tarifaire|grille de prix|"
            "remise|conditions de vente|prix conseille"
        ),
    }

    #
    # Noms de fichiers qui annoncent une nature
    #

    NAME_PATTERNS: Dict[str, str] = {
        "proforma": (
            r"pro[\s_-]?forma|pf[\s_-]?\d"
        ),
        "commande": (
            r"\bbc[\s_-]?\d|bon[\s_-]?de[\s_-]?commande|"
            r"commande"
        ),
        "livraison": (
            r"\bbl[\s_-]?\d|bon[\s_-]?de[\s_-]?livraison|"
            r"bordereau|livraison"
        ),
        "facture": (
            r"\bfac[\s_-]?\d|facture|invoice|"
            r"\bft[\s_-]?\d"
        ),
        "tarif": (
            r"tarif|prix|price[\s_-]?list|grille"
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

        return re.sub(r"\s+", " ", stripped)

    #
    # --------------------------------------------------
    # Indices

    def _from_folder(
        self,
        path: Path,
    ) -> Optional[str]:

        """
        Le sous-dossier le plus profond qui nomme une nature.

        On remonte les parents du plus proche au plus lointain :
        "Gouts/Factures/2026/a.pdf" doit donner FACTURE, pas
        VENTES si le dossier racine portait "Ventes".
        """

        for parent in path.parents:

            key = self._plain(parent.name)

            if key in self.FOLDERS:

                return self.FOLDERS[key]

            for token, kind in self.FOLDERS.items():

                if token in key:

                    return kind

        return None

    def _from_name(
        self,
        path: Path,
    ) -> Optional[str]:

        stem = self._plain(path.stem)

        for kind, pattern in self.NAME_PATTERNS.items():

            if re.search(pattern, stem):

                return kind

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
    ) -> Dict[str, Any]:

        """
        Nature du document, avec l'indice retenu. Le champ "source"
        dit pourquoi : l'utilisateur peut contester une decision
        plutot que de la subir.
        """

        folder = self._from_folder(path)

        name = self._from_name(path)

        declared = (
            self._normalize_sheet(sheet_kind)
            if sheet_kind
            else None
        )

        #
        # Une feuille peut annoncer sa nature : "Factures 2026",
        # "Tarifs", "Ventes". C'est un indice fort, au meme titre
        # que le dossier.
        #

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
        # Aucun indice. Un classeur dont les roles portent une date
        # et un montant reste une source de ventes plausible ; tout
        # le reste est INCONNU et sera signale, jamais additionne.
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

    def _normalize_sheet(
        self,
        value: str,
    ) -> Optional[str]:

        key = self._plain(value)

        if not key:

            return None

        if key in self.FOLDERS:

            return self.FOLDERS[key]

        for token, kind in self.FOLDERS.items():

            if token in key:

                return kind

        return None
