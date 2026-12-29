import unittest
from pathlib import Path

from backend.core.memory.document_kind_classifier import (
    DocumentKindClassifier,
)


class DocumentKindClassifierTests(unittest.TestCase):
    def setUp(self):
        self.classifier = DocumentKindClassifier()

    def test_quote_filename_is_not_a_proforma_or_sale(self):
        result = self.classifier.classify(Path("Devis client.pdf"))

        self.assertEqual(result["kind"], DocumentKindClassifier.DEVIS)
        self.assertFalse(result["commercial"])
        self.assertTrue(result["tracked"])

    def test_quote_content_is_separate_from_proforma(self):
        result = self.classifier.classify(
            Path("document.pdf"),
            "Offre commerciale - offre de prix",
        )

        self.assertEqual(result["kind"], DocumentKindClassifier.DEVIS)

    def test_order_filename_is_tracked(self):
        result = self.classifier.classify(Path("CMD-2026-001.pdf"))

        self.assertEqual(result["kind"], DocumentKindClassifier.COMMANDE)
        self.assertFalse(result["commercial"])

    def test_sales_roles_override_weak_invoice_terms(self):
        result = self.classifier.classify(
            Path("budget.xlsx"),
            "Echeance, virement fournisseur",
            roles=["revenue", "commission"],
        )

        self.assertEqual(result["kind"], DocumentKindClassifier.VENTES)

    def test_explicit_invoice_cue_stays_out_of_sales(self):
        result = self.classifier.classify(
            Path("document.xlsx"),
            "Facture n 123, montant TTC",
            roles=["revenue", "commission"],
        )

        self.assertEqual(result["kind"], DocumentKindClassifier.FACTURE)


if __name__ == "__main__":
    unittest.main()
