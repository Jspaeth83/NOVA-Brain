"""
Choix de la bonne source dans un classeur.

Probleme resolu :

    Un classeur contient souvent a la fois une SYNTHESE
    (toutes les ventes sur une feuille) et le DETAIL
    (une feuille par mois reprenant les memes ventes).

    Tout additionner compte chaque vente deux fois.

Regle appliquee :

    1. on lit chaque feuille candidate ;
    2. on regroupe les feuilles qui se recouvrent (meme client,
       meme fournisseur, meme montant, meme date) ;
    3. dans chaque groupe, on garde LA feuille la plus complete,
       les autres etant des extraits ;
    4. les feuilles qui ne recouvrent rien sont conservees.

Aucune vente n'est supprimee sur critere arbitraire : deux
feuilles ne sont regroupees que si elles portent des lignes
identiques.

Alternative offerte : une feuille nommee explicitement comme
synthese ("synthese", "global", "total", "consolide") est
prioritaire et fait ecarter ses extraits.
"""

from typing import Any
from typing import Dict
from typing import List
from typing import Tuple


class SheetSelector:

    SUMMARY_KEYWORDS = (
        "synthese",
        "synth\u00e8se",
        "global",
        "total",
        "consolide",
        "consolid\u00e9",
        "recapitulatif",
        "r\u00e9capitulatif",
        "cumul",
    )

    def _fingerprint(
        self,
        row: Dict[str, Any],
    ) -> Tuple:

        return (
            self._key(row.get("client")),
            self._key(row.get("supplier")),
            self._key(row.get("product")),
            row.get("revenue"),
            row.get("commission"),
            self._key(row.get("order_date")),
            self._key(row.get("period")),
        )

    def _key(self, value: Any) -> str:

        if value is None:
            return ""

        return str(value).strip().upper()

    def _is_summary(self, sheet_name: str) -> bool:

        low = (sheet_name or "").lower()

        return any(
            keyword in low
            for keyword in self.SUMMARY_KEYWORDS
        )

    def select(
        self,
        sheets: List[Dict[str, Any]],
    ) -> Dict[str, Any]:

        """
        sheets : liste de dictionnaires

            {"name": nom de feuille, "rows": lignes extraites}

        Renvoie :

            {
              "kept": [(name, rows), ...],
              "skipped": [(name, reason), ...],
              "duplicates_removed": int,
            }
        """

        candidates = [
            entry
            for entry in sheets or []
            if entry.get("rows")
        ]

        if not candidates:

            return {
                "kept": [],
                "skipped": [],
                "duplicates_removed": 0,
            }

        #
        # Empreintes par feuille
        #

        prints: Dict[str, set] = {}

        sizes: Dict[str, int] = {}

        for entry in candidates:

            name = entry["name"]

            rows = entry["rows"]

            prints[name] = {
                self._fingerprint(row)
                for row in rows
            }

            sizes[name] = len(rows)

        kept: List[Dict[str, Any]] = []

        skipped: List[Dict[str, Any]] = []

        consumed = set()

        #
        # 1. les feuilles de synthese passent en premier
        #

        ordered = sorted(
            candidates,
            key=lambda entry: (
                not self._is_summary(
                    entry["name"]
                ),
                -sizes[entry["name"]],
            ),
        )

        for entry in ordered:

            name = entry["name"]

            if name in consumed:
                continue

            rows = entry["rows"]

            fingerprint = prints[name]

            #
            # On cherche d'autres feuilles couvertes par celle-ci
            #
            #
            # couverte = toutes ses lignes existent ici
            #

            covered = []

            for other in ordered:

                other_name = other["name"]

                if other_name == name:
                    continue

                if other_name in consumed:
                    continue

                other_print = prints[other_name]

                if not other_print:
                    continue

                if other_print.issubset(fingerprint):

                    covered.append(other_name)

            kept.append(
                {
                    "name": name,
                    "rows": rows,
                    "covers": covered,
                    "summary": (
                        self._is_summary(name)
                    ),
                }
            )

            consumed.add(name)

            for other_name in covered:

                consumed.add(other_name)

                skipped.append(
                    {
                        "name": other_name,
                        "reason": (
                            "lignes deja comptees "
                            f"par {name}"
                        ),
                    }
                )

        #
        # 2. controle final : on retire les lignes strictement
        #    identiques au sein des feuilles conservees.
        #

        seen = set()

        duplicates = 0

        tightened = []

        for entry in kept:

            rows = []

            for row in entry["rows"]:

                fingerprint = self._fingerprint(
                    row
                )

                if fingerprint in seen:

                    duplicates += 1

                    continue

                seen.add(fingerprint)

                rows.append(row)

            tightened.append(
                {
                    "name": entry["name"],
                    "rows": rows,
                    "covers": entry["covers"],
                    "summary": entry[
                        "summary"
                    ],
                }
            )

        return {
            "kept": tightened,
            "skipped": skipped,
            "duplicates_removed": duplicates,
        }
