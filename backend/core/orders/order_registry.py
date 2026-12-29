"""
Registre des commandes et factures pro forma.

Il vit dans le dossier de configuration de NOVA : ce sont des
donnees de travail, pas des documents a transmettre. Les FICHIERS
expediables, eux, sont ecrits dans le dossier Commandes de
Documents.

NUMEROTATION : une commande porte un numero de la forme
CMD-2026-0001, une facture pro forma PF-2026-0001. Le compteur
est derive du registre lui-meme : aucun numero n'est reutilise,
meme apres suppression d'une commande.

TOTAUX : calcules ici, jamais dans l'interface. Une seule source
pour le HT, la TVA et le TTC.
"""

from datetime import date
import math
from typing import Any
from typing import Dict
from typing import List
from typing import Optional

from backend.core.storage.workspace import (
    Workspace,
)


class OrderRegistry:

    CONFIG_NAME = "commandes.json"

    def __init__(self, *_ignored):

        self.workspace = Workspace.current()

        self.last_error = ""

    #
    # --------------------------------------------------
    # Lecture et ecriture

    def _load(self) -> Dict[str, Any]:

        stored = self.workspace.read_config(
            self.CONFIG_NAME,
            default={},
        ) or {}

        orders = stored.get("orders")

        if not isinstance(orders, list):

            orders = []

        counters = stored.get("counters")

        if not isinstance(counters, dict):

            counters = {}

        return {
            "orders": orders,
            "counters": counters,
            "company": stored.get("company", {}),
        }

    def _save(self, payload: Dict[str, Any]) -> bool:

        saved = self.workspace.write_config(
            self.CONFIG_NAME, payload
        )

        if not saved:

            self.last_error = (
                "Ecriture impossible dans "
                f"{self.workspace.config()}"
            )

        return saved

    #
    # --------------------------------------------------
    # Coordonnees de l'entreprise

    def company(self) -> Dict[str, Any]:

        stored = self._load()["company"]
        vat_rate = stored.get("vat_rate")
        try:
            vat_rate = float(vat_rate) if vat_rate is not None else None
        except (TypeError, ValueError):
            vat_rate = None
        if vat_rate is not None and (
            not math.isfinite(vat_rate) or not 0 <= vat_rate <= 100
        ):
            vat_rate = None

        return {
            "name": stored.get("name", ""),
            "address": stored.get("address", ""),
            "postal": stored.get("postal", ""),
            "city": stored.get("city", ""),
            "email": stored.get("email", ""),
            "phone": stored.get("phone", ""),
            "siret": stored.get("siret", ""),
            "vat": stored.get("vat", ""),
            "vat_rate": vat_rate,
        }

    def set_company(self, values: Dict[str, Any]) -> bool:

        payload = self._load()

        company = self.company()

        for key in company:

            if key in values:

                if key == "vat_rate":
                    raw_rate = values.get(key)
                    if raw_rate is None or raw_rate == "":
                        company[key] = None
                    else:
                        try:
                            rate = float(raw_rate)
                        except (TypeError, ValueError):
                            self.last_error = "Taux de TVA invalide."
                            return False
                        if not math.isfinite(rate) or not 0 <= rate <= 100:
                            self.last_error = "Le taux de TVA doit être compris entre 0 et 100."
                            return False
                        company[key] = rate
                else:
                    company[key] = str(
                        values.get(key) or ""
                    ).strip()

        payload["company"] = company

        return self._save(payload)

    #
    # --------------------------------------------------
    # Numerotation

    def _number(
        self,
        payload: Dict[str, Any],
        prefix: str,
    ) -> str:

        year = str(date.today().year)

        key = f"{prefix}-{year}"

        counters = payload["counters"]

        current = counters.get(key)

        if not isinstance(current, int):

            current = 0

        current += 1

        counters[key] = current

        return f"{prefix}-{year}-{current:04d}"

    #
    # --------------------------------------------------
    # Calcul

    @staticmethod
    def compute(
        lines: List[Dict[str, Any]],
        vat_rate: float,
    ) -> Dict[str, float]:

        total_ht = 0.0

        for line in lines or []:

            try:

                quantity = float(
                    line.get("quantity") or 0
                )

                price = float(
                    line.get("price") or 0
                )

            except (TypeError, ValueError):

                continue

            total_ht += quantity * price

        total_ht = round(total_ht, 2)

        if not math.isfinite(vat_rate) or not 0 <= vat_rate <= 100:
            raise ValueError("Taux de TVA invalide.")

        total_vat = round(
            total_ht * vat_rate / 100,
            2,
        )

        return {
            "total_ht": total_ht,
            "total_vat": total_vat,
            "total_ttc": round(
                total_ht + total_vat, 2
            ),
            "vat_rate": vat_rate,
        }

    #
    # --------------------------------------------------
    # Commandes

    def list(self) -> List[Dict[str, Any]]:

        orders = self._load()["orders"]

        return sorted(
            orders,
            key=lambda item: item.get("created", ""),
            reverse=True,
        )

    def get(self, number: str):

        for order in self.list():

            if order.get("number") == number:

                return order

        return None

    def create(
        self,
        supplier: str,
        client: str = "",
        lines: Optional[List[Dict[str, Any]]] = None,
        note: str = "",
    ) -> Dict[str, Any]:

        payload = self._load()

        lines = lines or []

        vat_rate = self.company()["vat_rate"]
        if vat_rate is None:
            raise ValueError(
                "Renseignez le taux de TVA dans les coordonnées "
                "avant de créer une commande."
            )
        totals = self.compute(lines, vat_rate)

        order = {
            "number": self._number(payload, "CMD"),
            "kind": "commande",
            "supplier": str(supplier or "").strip(),
            "client": str(client or "").strip(),
            "lines": lines,
            "note": str(note or "").strip(),
            "status": "brouillon",
            "created": date.today().isoformat(),
            "proforma_number": "",
            **totals,
        }

        payload["orders"].append(order)

        if not self._save(payload):
            raise ValueError(self.last_error)

        return order

    def update(
        self,
        number: str,
        changes: Dict[str, Any],
    ):

        payload = self._load()

        for order in payload["orders"]:

            if order.get("number") != number:

                continue

            for key in (
                "client",
                "supplier",
                "note",
                "status",
            ):

                if key in changes:

                    order[key] = str(
                        changes.get(key) or ""
                    ).strip()

            if "lines" in changes:

                order["lines"] = changes["lines"] or []

            vat_rate = order.get("vat_rate")
            if vat_rate is None:
                vat_rate = self.company()["vat_rate"]
            if vat_rate is None:
                raise ValueError(
                    "Taux de TVA absent de la commande et des coordonnées."
                )
            order.update(
                self.compute(order.get("lines", []), float(vat_rate))
            )

            if not self._save(payload):
                raise ValueError(self.last_error)

            return order

        return None

    def remove(self, number: str) -> bool:

        payload = self._load()

        before = len(payload["orders"])

        payload["orders"] = [
            order
            for order in payload["orders"]
            if order.get("number") != number
        ]

        if len(payload["orders"]) == before:

            return False

        return self._save(payload)

    #
    # --------------------------------------------------
    # Facture pro forma

    def make_proforma(self, number: str):

        payload = self._load()

        for order in payload["orders"]:

            if order.get("number") != number:
                continue

            if order.get("proforma_number"):

                return order

            order["proforma_number"] = (
                self._number(payload, "PF")
            )

            order["status"] = "proforma"

            self._save(payload)

            return order

        return None
