"""
Lecture des documents, avec cache PAR DOCUMENT.

CE QUI CHANGE :

le lecteur alimentait la memoire document par document, en
melangeant tout dans un seul objet. Impossible, dans ce schema,
de ne relire qu'un fichier : on ne savait pas ce qu'un document
avait apporte.

Desormais chaque document est lu dans une memoire ISOLEE, et
cette contribution est memorisee par DocumentCache sous la cle
chemin + taille + date. A la construction suivante, un document
inchange rend sa contribution depuis le cache ; seuls les
nouveaux et les modifies passent par le lecteur.

JUSTESSE :

l'isolement ne doit rien changer aux chiffres. Un document lu
seul dans une memoire vide produit les memes lignes que lorsqu'il
est lu au milieu des autres, SAUF pour les fusions de noms, qui
dependent de l'ensemble. C'est pourquoi :

  - la table de fusions est memorisee avec la contribution et
    rejouee avant l'assemblage ;
  - les contributions memorisees sont collectees d'abord, puis
    appliquees a la memoire finale dans l'ordre des documents —
    exactement l'ordre d'une lecture complete.

Le test test_document_cache.py verifie l'egalite stricte entre
une analyse cache froid et une analyse cache chaud.
"""

import copy
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List

from backend.core.memory.business_memory import (
    BusinessMemory,
)

from backend.core.memory.document_cache import (
    DocumentCache,
)

from backend.core.memory.sales_transaction import (
    SalesTransaction,
)


TRANSACTION_FIELDS = (
    "client",
    "supplier",
    "revenue",
    "commission",
    "commission_rate",
    "commission_manual",
    "commission_paid",
    "commission_paid_flag",
    "period",
    "order_date",
    "source_document",
)


class CachedDocumentReader:

    def __init__(self, reader=None):

        if reader is None:

            from backend.core.memory.universal_document_reader import (
                UniversalDocumentReader,
            )

            reader = UniversalDocumentReader()

        self.reader = reader

        self.used_cache = 0

        self.reread = 0

    #
    # --------------------------------------------------
    # Conversions

    def _transaction_to_dict(
        self,
        transaction: SalesTransaction,
    ) -> Dict[str, Any]:

        payload: Dict[str, Any] = {}

        for field in TRANSACTION_FIELDS:

            payload[field] = getattr(
                transaction,
                field,
                None,
            )

        return payload

    def _dict_to_transaction(
        self,
        payload: Dict[str, Any],
    ) -> SalesTransaction:

        values = {
            field: payload.get(field)
            for field in TRANSACTION_FIELDS
            if field in payload
        }

        return SalesTransaction(**values)

    def _products_of(
        self,
        memory: BusinessMemory,
    ) -> List[Dict[str, Any]]:

        return [
            copy.deepcopy(item)
            for item in memory.products
        ]

    def _clients_of(
        self,
        memory: BusinessMemory,
    ) -> List[Dict[str, Any]]:

        return [
            copy.deepcopy(item)
            for item in memory.clients
        ]

    def _suppliers_of(
        self,
        memory: BusinessMemory,
    ) -> List[Dict[str, Any]]:

        return [
            copy.deepcopy(item)
            for item in memory.suppliers
        ]

    #
    # --------------------------------------------------
    # Capture d'une lecture

    def _capture(
        self,
        memory: BusinessMemory,
        before,
    ) -> Dict[str, Any]:

        transactions = [
            self._transaction_to_dict(item)
            for item in memory.sales[
                before["sales"]:
            ]
        ]

        merged = {}

        for entry in self.reader.merges[
            before["merges"]:
        ]:

            alias = entry.get("alias", "")

            if alias:

                merged[alias] = entry.get(
                    "canonical",
                    "",
                )

        return {
            "transactions": transactions,
            "products": self._products_of(
                memory
            ),
            "clients": self._clients_of(memory),
            "suppliers": self._suppliers_of(
                memory
            ),
            "merged": merged,
            "report": list(
                self.reader.report[
                    before["report"]:
                ]
            ),
            "errors": list(
                self.reader.errors[
                    before["errors"]:
                ]
            ),
            "origins": list(
                self.reader.origins[
                    before["origins"]:
                ]
            ),
            "sheet_decisions": list(
                self.reader.sheet_decisions
            ),
            "unreadable": list(
                self.reader.unreadable[
                    before["unreadable"]:
                ]
            ),
            "tracked": list(self.reader.tracked),
            "kind_counts": dict(
                self.reader.kind_counts
            ),
            "reference_sheet": (
                self.reader.reference_sheet
            ),
        }

    #
    # --------------------------------------------------
    # Rejeu d'une contribution

    def _mark(self, memory: BusinessMemory) -> Dict[str, int]:

        return {
            "sales": len(memory.sales),
        }

    def replay(
        self,
        contribution: Dict[str, Any],
        collected: Dict[str, Any],
    ) -> None:

        """
        Additionne une contribution a celles deja collectees.

        Les transactions ne sont PAS encore posees dans la
        memoire : elles sont mises de cote, pour etre ajoutees
        dans l'ordre des documents. C'est ce qui preserve le
        resultat d'une lecture complete.
        """

        for payload in contribution.get(
            "transactions",
            [],
        ):

            collected["transactions"].append(
                self._dict_to_transaction(payload)
            )

        for product in contribution.get(
            "products",
            [],
        ):

            collected["products"].append(product)

        for client in contribution.get(
            "clients",
            [],
        ):

            collected["clients"].append(client)

        for supplier in contribution.get(
            "suppliers",
            [],
        ):

            collected["suppliers"].append(supplier)

        merged = contribution.get("merged") or {}

        if isinstance(merged, dict):

            for alias, canonical in merged.items():

                collected["merged"].setdefault(
                    alias,
                    canonical,
                )

        collected["report"].extend(
            contribution.get("report", [])
        )

        collected["errors"].extend(
            contribution.get("errors", [])
        )

        collected["origins"].extend(
            contribution.get("origins", [])
        )

        collected["unreadable"].extend(
            contribution.get(
                "unreadable",
                [],
            )
        )

        collected["tracked"].extend(
            contribution.get("tracked", [])
        )

        for kind, count in (
            contribution.get(
                "kind_counts",
                {},
            )
            or {}
        ).items():

            collected["kind_counts"][kind] = (
                collected["kind_counts"].get(
                    kind,
                    0,
                )
                + int(count)
            )

        reference = contribution.get(
            "reference_sheet",
            "",
        )

        if reference:

            collected["reference_sheet"] = (
                reference
            )

        sheets = contribution.get(
            "sheet_decisions",
            [],
        )

        if sheets and not collected[
            "sheet_decisions"
        ]:

            collected["sheet_decisions"] = list(
                sheets
            )

    #
    # --------------------------------------------------
    # Assemblage

    def _apply(
        self,
        memory: BusinessMemory,
        collected: Dict[str, Any],
        merges: List[Dict[str, Any]],
    ) -> None:

        """
        Pose les contributions collectees dans la memoire.

        L'ordre compte : les fusions d'abord (elles renomment les
        lignes), puis les transactions, puis les produits. C'est
        l'ordre d'une lecture complete, donc le resultat est le
        meme.
        """

        for entry in merges:

            alias = entry.get("alias", "")

            canonical = entry.get(
                "canonical",
                "",
            )

            if not alias or not canonical:

                continue

            self.reader.registry.declare_alias(
                alias,
                canonical,
            )

        mapping = {
            entry.get("alias", ""): entry.get(
                "canonical",
                "",
            )
            for entry in merges
            if entry.get("alias")
        }

        for alias, canonical in (
            collected["merged"].items()
        ):

            mapping.setdefault(alias, canonical)

            self.reader.registry.declare_alias(
                alias,
                canonical,
            )

        for transaction in collected[
            "transactions"
        ]:

            if mapping:

                transaction.supplier = mapping.get(
                    transaction.supplier,
                    transaction.supplier,
                )

                transaction.client = mapping.get(
                    transaction.client,
                    transaction.client,
                )

            memory.add_sale(transaction)

        for product in collected["products"]:

            memory.add_product(product)

        for client in collected["clients"]:

            memory.add_client(client)

        for supplier in collected[
            "suppliers"
        ]:

            memory.add_supplier(supplier)

    #
    # --------------------------------------------------
    # Point d'entree

    def build_into(
        self,
        memory: BusinessMemory,
        documents,
        known_suppliers=None,
    ) -> Dict[str, int]:

        collected = {
            "transactions": [],
            "products": [],
            "clients": [],
            "suppliers": [],
            "merged": {},
            "report": [],
            "errors": [],
            "origins": [],
            "sheet_decisions": [],
            "unreadable": [],
            "tracked": [],
            "kind_counts": {},
            "reference_sheet": "",
        }

        paths: List[Path] = []

        pending: List[Any] = []

        for document in documents or []:

            path = Path(document.record.path)

            if not path.exists():

                continue

            paths.append(path)

            contribution = DocumentCache.get(
                path
            )

            if contribution is None:

                pending.append((document, path))

                continue

            self.used_cache += 1

            self.replay(contribution, collected)

        if pending:

            self._read_fresh(
                pending,
                collected,
            )

        DocumentCache.keep_only(paths)

        DocumentCache.save()

        #
        # Le registre de lieux a besoin de l'ensemble des noms
        # vus pour arbitrer les fusions.
        #

        names: List[str] = []

        counts: Dict[str, int] = {}

        for transaction in collected[
            "transactions"
        ]:

            for value in (
                transaction.supplier,
                transaction.client,
            ):

                if not value:

                    continue

                names.append(value)

                counts[value] = (
                    counts.get(value, 0) + 1
                )

        if counts:

            self.reader.registry.add_counts(
                counts
            )

        merges = list(self.reader.merges)

        if merge_entries := self._merge_entries(
            collected
        ):

            merges = merge_entries + [
                entry
                for entry in merges
                if entry.get("alias")
                not in {
                    item.get("alias")
                    for item in merge_entries
                }
            ]

        self._apply(
            memory,
            collected,
            merges,
        )

        #
        # La memoire reste totalement portee par les definitions
        # globales de BusinessMemory : un client ajoute par un
        # document l'est aussi par un autre, sans doublon.
        #

        for client in collected["clients"]:

            memory.add_client(client)

        for supplier in collected[
            "suppliers"
        ]:

            memory.add_supplier(supplier)

        self._publish(collected)

        return {
            "sales": len(collected["transactions"]),
            "products": len(memory.products),
            "ignored": len(collected["errors"]),
            "documents": len(paths),
            "cached": self.used_cache,
            "reread": self.reread,
        }

    def _merge_entries(
        self,
        collected: Dict[str, Any],
    ) -> List[Dict[str, Any]]:

        return [
            {
                "alias": alias,
                "canonical": canonical,
            }
            for alias, canonical in (
                collected["merged"].items()
            )
        ]

    #
    # --------------------------------------------------
    # Lecture fraiche des documents manquants

    def _read_fresh(
        self,
        pending,
        collected: Dict[str, Any],
    ) -> None:

        for document, path in pending:

            self.reread += 1

            isolated = BusinessMemory()

            #
            # Le lecteur est remis a zero pour chaque document :
            # ses rapports ne portent alors que ce document.
            #

            self.reader.reset()

            sheet = BusinessMemory()

            before = {
                "sales": 0,
                "merges": 0,
                "report": 0,
                "errors": 0,
                "origins": 0,
                "unreadable": 0,
            }

            self.reader.build_into(
                sheet,
                [document],
                known_suppliers=known_suppliers_or_empty(
                    known_suppliers
                ),
            )

            contribution = self._capture(
                sheet,
                before,
            )

            DocumentCache.put(
                path,
                contribution,
            )

            self.replay(contribution, collected)

            del isolated

    #
    # --------------------------------------------------
    # Rapports

    def _publish(
        self,
        collected: Dict[str, Any],
    ) -> None:

        self.reader.report = list(
            collected["report"]
        )

        self.reader.errors = list(
            collected["errors"]
        )

        self.reader.origins = list(
            collected["origins"]
        )

        self.reader.unreadable = list(
            collected["unreadable"]
        )

        self.reader.tracked = list(
            collected["tracked"]
        )

        self.reader.kind_counts = dict(
            collected["kind_counts"]
        )

        if collected["sheet_decisions"]:

            self.reader.sheet_decisions = list(
                collected["sheet_decisions"]
            )

        if collected["reference_sheet"]:

            self.reader.reference_sheet = (
                collected["reference_sheet"]
            )


def known_suppliers_or_empty(value):

    return [
        name
        for name in (value or [])
        if name
    ]
