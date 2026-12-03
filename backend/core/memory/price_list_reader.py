"""
Lecture des tarifs en texte libre (PDF, Word, TXT).

Un tarif fournisseur se presente rarement comme un tableau :

    DOMAINE EXEMPLE
    Crémant de Bourgogne
    Réserve BRUT blanc 75cl        7,50
    Chardonnay BRUT blanc 75cl      8,00
    VIGNERONS DE BUXY
    Bourgogne Aligoté 2024 blanc 75cl   5,65

Le fournisseur n'est pas dans une colonne : il est en TITRE DE
SECTION. Les lignes suivantes lui appartiennent jusqu'au titre
suivant.

Ce module reconstitue cela :

    - une ligne terminee par un prix devient un produit ;
    - une ligne courte, sans prix, ecrite en capitales ou
      commencant par un mot d'exploitation (domaine, cave,
      vignerons, clos) devient le fournisseur courant ;
    - les mentions de bruit (en-tete, adresse, mail, titre de
      tarif) ne deviennent jamais un fournisseur.

Aucune donnee n'est inventee : une ligne sans prix n'est pas un
produit, et un titre sans lignes derriere ne produit rien.
"""

import re
from typing import Any
from typing import Dict
from typing import List
from typing import Optional


class PriceListReader:

    #
    # Un prix : nombre a deux decimales en fin de ligne.
    #

    PRICE_LINE = re.compile(
        r"^(?P<label>.*?)\s+"
        r"(?P<price>\d{1,4}(?:[.,]\d{2}))\s*"
        r"(?P<unit>€|EUR)?\s*$"
    )

    #
    # Mots d'exploitation : un titre qui en porte un est un
    # fournisseur.
    #

    ESTATE_WORDS = (
        "domaine",
        "cave",
        "vignerons",
        "vigneron",
        "clos",
        "château",
        "chateau",
        "maison",
        "maison de",
        "cellier",
        "coopérative",
        "cooperative",
        "distillerie",
        "brasserie",
        "négociant",
        "negociant",
        "earl",
        "scea",
        "sarl",
        "sas",
    )

    #
    # Mentions de bruit : jamais un fournisseur, jamais un produit.
    #

    NOISE = (
        "rue ",
        "avenue ",
        "boulevard ",
        "chemin ",
        "route ",
        "cedex",
        "@",
        "http",
        "www.",
        "tel ",
        "tél ",
        "tél:",
        "telephone",
        "téléphone",
        "siret",
        "tva ",
        "ape ",
        "rcs ",
        "tarif",
        "prix ",
        "conditions",
        "remise",
        "franco",
        "livraison",
        "minimum",
        "commande",
        "validité",
        "validite",
        "départ",
        "depart",
        "page ",
        "sommaire",
        "offre",
        "catalogue",
        "document",
        "édito",
        "edito",
    )

    #
    # Mots que l'on retrouve dans un libelle de produit.
    #

    PRODUCT_WORDS = (
        "cl",
        "blanc",
        "rouge",
        "rosé",
        "rose",
        "brut",
        "bio",
        "rouge",
        "vintage",
        "cuvée",
        "cuvee",
        "1er cru",
        "premier cru",
        "magnum",
        "bouteille",
        "bidon",
        "pack",
        "colis",
        "kg",
        "g ",
        "l ",
        "ml",
        "pièce",
        "piece",
        "unité",
        "unite",
    )

    MIN_TITLE_LENGTH = 3

    MAX_TITLE_LENGTH = 48

    def _clean(self, line: str) -> str:

        return re.sub(r"\s+", " ", line or "").strip()

    def _is_noise(self, line: str) -> bool:

        low = line.lower()

        return any(
            token in low
            for token in self.NOISE
        )

    def _to_price(self, raw: str) -> Optional[float]:

        text = raw.replace(",", ".")

        try:

            value = float(text)

        except ValueError:

            return None

        if value <= 0 or value > 100000:
            return None

        return round(value, 2)

    def _looks_like_estate(
        self,
        line: str,
    ) -> bool:

        low = line.lower()

        if any(
            word in low
            for word in self.ESTATE_WORDS
        ):
            return True

        #
        # Tout en capitales, sans prix, assez court : titre.
        #

        letters = [
            c for c in line if c.isalpha()
        ]

        if not letters:
            return False

        upper = sum(
            1 for c in letters if c.isupper()
        ) / len(letters)

        return (
            upper >= 0.85
            and len(line) <= self.MAX_TITLE_LENGTH
        )

    def _split_label(
        self,
        label: str,
    ) -> Dict[str, Any]:

        """
        Separe un libelle en designation, contenance et couleur
        quand c'est possible. Rien n'est invente : ce qui n'est pas
        reconnu reste dans la designation.
        """

        text = self._clean(label)

        volume = ""
        colour = ""

        match = re.search(
            r"(\d+(?:[.,]\d+)?)\s*(cl|ml|l)\b",
            text,
            re.IGNORECASE,
        )

        if match:

            volume = (
                f"{match.group(1)}"
                f"{match.group(2).lower()}"
            )

        for candidate in (
            "blanc",
            "rouge",
            "rosé",
            "rose",
        ):

            if re.search(
                r"\b" + candidate + r"\b",
                text,
                re.IGNORECASE,
            ):

                colour = candidate

                break

        return {
            "designation": text,
            "volume": volume,
            "colour": colour,
        }

    def read(
        self,
        text: str,
        source: str = "",
    ) -> List[Dict[str, Any]]:

        if not text:
            return []

        rows: List[Dict[str, Any]] = []

        fournisseur = ""

        for raw in text.splitlines():

            line = self._clean(raw)

            if not line:
                continue

            if self._is_noise(line):
                continue

            match = self.PRICE_LINE.match(line)

            if match:

                price = self._to_price(
                    match.group("price")
                )

                if price is None:
                    continue

                label = self._clean(
                    match.group("label")
                )

                if len(label) < self.MIN_TITLE_LENGTH:
                    continue

                #
                # Un libelle qui n'est qu'un titre n'est pas un
                # produit : on le traite comme un titre.
                #

                if self._looks_like_estate(label) and len(
                    label.split()
                ) <= 3:

                    fournisseur = label

                    continue

                details = self._split_label(label)

                rows.append(
                    {
                        "client": "",
                        "supplier": fournisseur,
                        "product": (
                            details[
                                "designation"
                            ]
                        ),
                        "price": price,
                        "volume": details[
                            "volume"
                        ],
                        "colour": details[
                            "colour"
                        ],
                        "revenue": None,
                        "commission": None,
                        "quantity": None,
                        "period": "",
                        "order_date": "",
                        "ean": "",
                        "packaging": details[
                            "volume"
                        ],
                        "source_document": source,
                    }
                )

                continue

            #
            # Ligne sans prix : candidate au titre de fournisseur.
            #

            if (
                self.MIN_TITLE_LENGTH
                <= len(line)
                <= self.MAX_TITLE_LENGTH
                and self._looks_like_estate(line)
            ):

                fournisseur = line

        return rows
