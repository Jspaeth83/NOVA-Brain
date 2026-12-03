"""
Lecture des tarifs en texte libre (PDF, Word, TXT).

Un tarif fournisseur se presente rarement comme un tableau :

    DOMAINE EXEMPLE
    Crémant de Bourgogne
    Réserve BRUT blanc 75cl        7,50
    VIGNERONS DE BUXY
    Bourgogne Aligoté 2024 blanc 75cl   5,65

Hierarchie reelle :

    fournisseur  : celui du DOCUMENT (chemin ou en-tete)
    maison       : le TITRE DE SECTION interne (domaine, cave)
    produit      : la ligne terminee par un prix

Le titre de section n'est donc JAMAIS un fournisseur : il devient
la maison, rattachee au fournisseur du document.

Si le document n'a pas de fournisseur identifiable, le titre de
section est conserve comme fournisseur de secours, avec sa source
indiquee : rien n'est perdu, et l'utilisateur peut le corriger.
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

    SECTION_WORDS = (
        "grands formats",
        "grand format",
        "les domaines",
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
        supplier: str = "",
        supplier_source: str = "",
    ) -> List[Dict[str, Any]]:

        """
        supplier : fournisseur du DOCUMENT, deja resolu
        (chemin, email ou en-tete).

        S'il est fourni, les titres de section deviennent des
        MAISONS. S'il est vide, le titre de section sert de
        fournisseur de secours.
        """

        if not text:
            return []

        rows: List[Dict[str, Any]] = []

        document_supplier = supplier

        house = ""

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

                    house = label

                    if not document_supplier:

                        document_supplier = (
                            label
                        )

                    continue

                details = self._split_label(
                    label
                )

                rows.append(
                    {
                        "client": "",
                        "supplier": (
                            document_supplier
                        ),
                        "house": house,
                        "supplier_source": (
                            supplier_source
                            or (
                                "titre de section"
                                if not supplier
                                else "document"
                            )
                        ),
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

                house = line

                if not document_supplier:

                    document_supplier = line

        return rows
