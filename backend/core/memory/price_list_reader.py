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

Le module reconstitue cela :

    - une ligne terminee par un prix devient un produit ;
    - une ligne courte sans prix, en capitales ou portant un mot
      d'exploitation (domaine, cave, vignerons, clos), devient le
      fournisseur courant ;
    - les rubriques de catalogue ("grands formats", "les domaines",
      "magnums", "sélections") ne sont JAMAIS un fournisseur ;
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

    PRICE_LINE = re.compile(
        r"^(?P<label>.*?)\s+"
        r"(?P<price>\d{1,4}(?:[.,]\d{2}))\s*"
        r"(?P<unit>\u20ac|EUR)?\s*$"
    )

    ESTATE_WORDS = (
        "domaine",
        "cave",
        "vignerons",
        "vigneron",
        "clos",
        "ch\u00e2teau",
        "chateau",
        "maison",
        "cellier",
        "coop\u00e9rative",
        "cooperative",
        "distillerie",
        "brasserie",
        "n\u00e9gociant",
        "negociant",
        "earl",
        "scea",
        "sarl",
        "sas",
    )

    #
    # Rubriques de catalogue : ce sont des classements, pas des
    # maisons. Elles ne doivent jamais devenir un fournisseur.
    #

    SECTION_WORDS = (
        "grands formats",
        "grand format",
        "les domaines",
        "les domaines ",
        "magnums",
        "magnum",
        "s\u00e9lections",
        "selections",
        "s\u00e9lection",
        "selection",
        "les classiques",
        "les originaux",
        "exception",
        "d\u00e9couvertes",
        "decouvertes",
        "th\u00e9saurus",
        "thesaurus",
        "les p\u00e9pites",
        "les pepites",
        "coffret",
        "coffrets",
        "nouveaut\u00e9s",
        "nouveautes",
        "promotions",
        "les incontournables",
        "nos coups de coeur",
        "vins mousseux",
        "vins tranquilles",
        "cr\u00e8mes,",
        "cr\u00e8mes et",
    )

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
        "t\u00e9l ",
        "t\u00e9l:",
        "telephone",
        "t\u00e9l\u00e9phone",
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
        "validit\u00e9",
        "validite",
        "d\u00e9part",
        "depart",
        "page ",
        "sommaire",
        "offre",
        "catalogue",
        "document",
        "\u00e9dito",
        "edito",
    )

    MIN_TITLE_LENGTH = 3

    MAX_TITLE_LENGTH = 48

    def _clean(self, line: str) -> str:

        return re.sub(
            r"\s+",
            " ",
            line or "",
        ).strip()

    def _is_noise(self, line: str) -> bool:

        low = line.lower()

        return any(
            token in low
            for token in self.NOISE
        )

    def _is_section(self, line: str) -> bool:

        low = line.lower().strip()

        for word in self.SECTION_WORDS:

            if low == word.strip():
                return True

            if low.startswith(word):
                return True

        return False

    def _to_price(self, raw: str):

        text = raw.replace(",", ".")

        try:

            value = float(text)

        except ValueError:

            return None

        if value <= 0 or value > 100000:
            return None

        return round(value, 2)

    def _looks_like_estate(self, line: str) -> bool:

        low = line.lower()

        if any(
            word in low
            for word in self.ESTATE_WORDS
        ):
            return True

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
            "ros\u00e9",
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

            if self._is_section(line):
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

                if self._is_section(label):
                    continue

                if (
                    self._looks_like_estate(label)
                    and len(label.split()) <= 3
                ):

                    fournisseur = label

                    continue

                details = self._split_label(label)

                rows.append(
                    {
                        "client": "",
                        "supplier": fournisseur,
                        "product": details[
                            "designation"
                        ],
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

            if (
                self.MIN_TITLE_LENGTH
                <= len(line)
                <= self.MAX_TITLE_LENGTH
                and self._looks_like_estate(line)
            ):

                fournisseur = line

        return rows
