"""
Portefeuille des fournisseurs representes.

Regle metier NOVA : l'agent commercial represente TOUS les
fournisseurs qui figurent dans ses ventes. Il n'y a donc pas a
distinguer un mandat d'un simple achat, ni a saisir une colonne
supplementaire.

Le portefeuille est donc deduit des documents eux-memes :

    - tout fournisseur present dans les ventes est "represente" ;
    - un fichier vault/portefeuille.json reste possible pour
      preciser une marque et un niveau de priorite, mais il est
      FACULTATIF et ne retire jamais un fournisseur.

Aucun fournisseur n'est inventé : la liste vient des documents.
"""

import json
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List


class Portfolio:

    FILE_NAME = "portefeuille.json"

    DEFAULT_ROLE = "represente"

    DEFAULT_PRIORITY = 2

    def __init__(
        self,
        vault_path: str = "vault",
    ):

        self.path = Path(
            vault_path
        ) / self.FILE_NAME

        self.declared: List[
            Dict[str, Any]
        ] = []

        self.suppliers: List[
            Dict[str, Any]
        ] = []

        self._load()

    #
    # --------------------------------------------------
    # Fichier facultatif de precisions

    def _load(self) -> None:

        if not self.path.exists():
            return

        try:

            content = json.loads(
                self.path.read_text(
                    encoding="utf-8"
                )
            )

        except Exception:

            return

        if isinstance(content, list):

            entries = content

        else:

            entries = content.get(
                "suppliers",
                [],
            )

        for entry in entries or []:

            if isinstance(entry, str):

                self.declared.append(
                    {
                        "name": entry,
                        "role": (
                            self.DEFAULT_ROLE
                        ),
                        "priority": (
                            self.DEFAULT_PRIORITY
                        ),
                        "brands": [],
                    }
                )

                continue

            name = str(
                entry.get("name", "") or ""
            ).strip()

            if not name:
                continue

            self.declared.append(
                {
                    "name": name,
                    "role": str(
                        entry.get(
                            "role",
                            self.DEFAULT_ROLE,
                        )
                    ),
                    "priority": int(
                        entry.get(
                            "priority",
                            self.DEFAULT_PRIORITY,
                        )
                        or self.DEFAULT_PRIORITY
                    ),
                    "brands": entry.get(
                        "brands",
                        [],
                    ),
                }
            )

    #
    # --------------------------------------------------
    # Construction depuis les ventes

    def build_from(
        self,
        revenue_by_supplier: Dict[str, float],
    ) -> None:

        declared = {
            entry["name"]: entry
            for entry in self.declared
        }

        suppliers = []

        for supplier, revenue in sorted(
            revenue_by_supplier.items(),
            key=lambda item: item[1],
            reverse=True,
        ):

            extra = declared.get(supplier)

            suppliers.append(
                {
                    "name": supplier,
                    "revenue": round(revenue, 2),
                    "role": (
                        extra["role"]
                        if extra
                        else self.DEFAULT_ROLE
                    ),
                    "priority": (
                        extra["priority"]
                        if extra
                        else self.DEFAULT_PRIORITY
                    ),
                    "brands": (
                        extra["brands"]
                        if extra
                        else []
                    ),
                }
            )

        self.suppliers = suppliers

    #
    # --------------------------------------------------
    # Lecture

    def is_empty(self) -> bool:

        return not self.suppliers

    def map(self) -> Dict[str, Dict[str, Any]]:

        return {
            entry["name"]: entry
            for entry in self.suppliers
        }

    def contains(self, name: str) -> bool:

        if not name:
            return False

        return name in self.map()

    def apply(
        self,
        revenue_by_supplier: Dict[str, float],
    ) -> List[Dict[str, Any]]:

        self.build_from(
            revenue_by_supplier
        )

        return self.suppliers

    def undeclared(
        self,
        revenue_by_supplier: Dict[str, float],
    ) -> List[str]:

        #
        # Puisque le portefeuille est deduit des ventes, il n'y a
        # jamais de fournisseur non declare. La methode reste pour
        # compatibilite.
        #

        return []

    def template(self) -> Dict[str, Any]:

        return {
            "suppliers": [
                {
                    "name": (
                        "Nom exact du fournisseur"
                    ),
                    "role": self.DEFAULT_ROLE,
                    "priority": 1,
                    "brands": [
                        "Marque portee, si utile"
                    ],
                }
            ]
        }
