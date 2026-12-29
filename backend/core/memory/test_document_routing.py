import csv
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import openpyxl

from backend.core.memory.business_memory import BusinessMemory
from backend.core.memory.universal_document_reader import (
    UniversalDocumentReader,
)


class DocumentRoutingTests(unittest.TestCase):
    def test_quotes_and_orders_never_feed_sales(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            quote_path = root / "Devis client.xlsx"
            workbook = openpyxl.Workbook()
            sheet = workbook.active
            sheet.append(["DEVIS"])
            sheet.append(["Client", "Produit", "Total TTC"])
            sheet.append(["Exemple", "Produit", 125])
            workbook.save(quote_path)

            order_path = root / "CMD-2026-001.csv"
            with order_path.open("w", newline="", encoding="utf-8") as file:
                csv.writer(file).writerows(
                    [
                        ["Bon de commande", "Client", "Montant"],
                        ["CMD-2026-001", "Exemple", "250"],
                    ]
                )

            documents = [
                SimpleNamespace(
                    record=SimpleNamespace(path=str(path)),
                    content="",
                )
                for path in (quote_path, order_path)
            ]
            memory = BusinessMemory()
            reader = UniversalDocumentReader()
            reader.build_into(memory, documents)

        self.assertEqual(memory.sales, [])
        self.assertEqual(
            {item["kind"] for item in reader.classified_documents},
            {"devis", "commande"},
        )


if __name__ == "__main__":
    unittest.main()
