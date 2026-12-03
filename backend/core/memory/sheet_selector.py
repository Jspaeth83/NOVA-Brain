"""
Choix de la source de ventes dans un classeur.

Regle metier validee :

    Une feuille de SYNTHESE fait reference. Quand elle existe,
    les onglets mensuels sont des extraits : ils ne sont pas
    relus, sinon chaque vente serait comptee deux fois.

    Aucune ligne n'est jamais fusionnee. Deux ventes qui se
    ressemblent restent deux ventes : la date de commande prouve
    qu'il s'agit de commandes differentes.

Une feuille est consideree comme synthese si :

    - elle porte a la fois une colonne d'identite client et une
      colonne d'identite fournisseur ;
    - elle est plus longue que les autres candidates ;
    - son nom evoque une synthese (facultatif, renforce le choix).

Toutes les feuilles restantes qui ne portent que des ventes (donc
couvertes par la synthese) sont ecartees avec leur motif.
"""

from typing import Any
from typing import Dict
from typing import List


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

    MONTH_KEYWORDS = (
        "janvier",
        "fevrier",
        "f\u00e9vrier",
        "mars",
        "avril",
        "mai",
        "juin",
        "juillet",
        "aout",
        "ao\u00fbt",
        "septembre",
        "octobre",
        "novembre",
        "decembre",
        "d\u00e9cembre",
    )

    def _is_month_sheet(self, name: str) -> bool:

        low = (name or "").lower()

        return any(
            keyword in low
            for keyword in self.MONTH_KEYWORDS
        )

    def _is_summary_name(self, name: str) -> bool:

        low = (name or "").lower()

        return any(
            keyword in low
            for keyword in self.SUMMARY_KEYWORDS
        )

    def _has_identity_pair(self, rows) -> bool:

        for row in rows[:5]:

            if row.get("client") and row.get(
                "supplier"
            ):
                return True

        return False

    def select(
        self,
        sheets: List[Dict[str, Any]],
    ) -> Dict[str, Any]:

        candidates = [
            entry
            for entry in sheets or []
            if entry.get("rows")
        ]

        if not candidates:

            return {
                "kept": [],
                "skipped": [],
                "reference": "",
            }

        #
        # 1. La synthese : identite client ET fournisseur,
        #    la plus longue, avec bonus si le nom l'annonce.
        #

        scored = []

        for entry in candidates:

            rows = entry["rows"]

            has_pair = self._has_identity_pair(
                rows
            )

            name_bonus = (
                1
                if self._is_summary_name(
                    entry["name"]
                )
                else 0
            )

            month_penalty = (
                1
                if self._is_month_sheet(
                    entry["name"]
                )
                else 0
            )

            scored.append(
                {
                    "entry": entry,
                    "has_pair": has_pair,
                    "score": (
                        (100000 if has_pair else 0)
                        + name_bonus * 10000
                        - month_penalty * 10000
                        + len(rows)
                    ),
                }
            )

        scored.sort(
            key=lambda item: item["score"],
            reverse=True,
        )

        best = scored[0]

        #
        # La feuille de reference doit porter les deux identites.
        # Sinon il n'y a pas de synthese : on garde tout.
        #

        if not best["has_pair"]:

            return {
                "kept": [
                    {
                        "name": entry["name"],
                        "rows": entry["rows"],
                        "covers": [],
                        "summary": (
                            self._is_summary_name(
                                entry["name"]
                            )
                        ),
                    }
                    for entry in candidates
                ],
                "skipped": [],
                "reference": "",
            }

        reference = best["entry"]

        reference_name = reference["name"]

        kept = [
            {
                "name": reference_name,
                "rows": reference["rows"],
                "covers": [],
                "summary": (
                    self._is_summary_name(
                        reference_name
                    )
                ),
            }
        ]

        skipped = []

        for entry in candidates:

            name = entry["name"]

            if name == reference_name:
                continue

            rows = entry["rows"]

            #
            # Toute autre feuille portant des ventes est un extrait
            # de la synthese : elle est ecartee. Aucune de ses
            # lignes n'est fusionnee ni recopiee.
            #

            if self._has_identity_pair(rows):

                reason = (
                    "extrait de "
                    f"{reference_name}"
                )

                if self._is_month_sheet(name):

                    reason = (
                        "onglet mensuel, "
                        "extrait de "
                        f"{reference_name}"
                    )

                skipped.append(
                    {
                        "name": name,
                        "reason": reason,
                        "rows": len(rows),
                    }
                )

                continue

            #
            # Une feuille qui ne porte pas de ventes completes
            # (annuaire clients, tarifs, objectifs) n'entre pas
            # dans le perimetre du choix de source.
            #

            skipped.append(
                {
                    "name": name,
                    "reason": (
                        "pas une liste de ventes "
                        "complete"
                    ),
                    "rows": len(rows),
                }
            )

        return {
            "kept": kept,
            "skipped": skipped,
            "reference": reference_name,
        }
