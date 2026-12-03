"""
Portefeuille : les fournisseurs que TU representes.

Sans cette information, NOVA ne peut pas prioriser justement : un
fournisseur a 766 EUR peut etre strategique si c'est ta marque.

Le portefeuille est declare par l'utilisateur dans
vault/portefeuille.json et n'est jamais deduit d'un montant.
"""

import json
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List


class Portfolio:

    FILE_NAME = "portefeuille.json"

    def __init__(self, vault_path: str = "vault"):

        self.path = Path(vault_path) / self.FILE_NAME

        self.suppliers: List[Dict[str, Any]] = []

        self._load()

    def _load(self):

        if not self.path.exists():
            return

        try:

            content = json.loads(
                self.path.read_text(encoding="utf-8")
            )

        except Exception:

            return

        if isinstance(content, list):

            suppliers = content

        else:

            suppliers = content.get("suppliers", [])

        for entry in suppliers or []:

            if isinstance(entry, str):

                self.suppliers.append(
                    {
                        "name": entry,
                        "role": "represente",
                        "priority": 2,
                        "brands": [],
                    }
                )

                continue

            name = str(entry.get("name", "") or "").strip()

            if not name:
                continue

            self.suppliers.append(
                {
                    "name": name,
                    "role": str(
                        entry.get("role", "represente")
                    ),
                    "priority": int(
                        entry.get("priority", 2) or 2
                    ),
                    "brands": entry.get("brands", []),
                }
            )

    def is_empty(self):

        return not self.suppliers

    def map(self):

        return {
            entry["name"]: entry
            for entry in self.suppliers
        }

    def apply(self, revenue_by_supplier):

        known = self.map()

        rows = []

        for supplier, revenue in sorted(
            revenue_by_supplier.items(),
            key=lambda item: item[1],
            reverse=True,
        ):

            entry = known.get(supplier)

            rows.append(
                {
                    "supplier": supplier,
                    "revenue": round(revenue, 2),
                    "in_portfolio": entry is not None,
                    "role": (
                        entry["role"]
                        if entry
                        else "non declare"
                    ),
                    "priority": (
                        entry["priority"]
                        if entry
                        else 0
                    ),
                }
            )

        return rows

    def undeclared(self, revenue_by_supplier):

        known = self.map()

        return [
            supplier
            for supplier in revenue_by_supplier
            if supplier not in known
        ]

    def template(self):

        return {
            "suppliers": [
                {
                    "name": "Nom exact du fournisseur",
                    "role": "represente",
                    "priority": 1,
                    "brands": ["Marque que tu portes"],
                }
            ]
        }
