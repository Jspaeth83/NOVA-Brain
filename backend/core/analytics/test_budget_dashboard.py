import unittest
from datetime import date, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from openpyxl import Workbook

from backend.core.analytics.budget_dashboard import BudgetDashboardBuilder


class BudgetDashboardTests(unittest.TestCase):
    def setUp(self):
        self.temporary = TemporaryDirectory()
        self.root = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def test_builds_actuals_targets_accounts_and_future_pipeline(self):
        workbook = Workbook()
        transactions = workbook.active
        transactions.title = "Commissions sur CA par fournisseur"
        transactions.append(
            ["Mois", "Date de commande", "Client", "Fournisseur", "CA brut (€)", "Commission (%)", "Commission (€)"]
        )
        transactions.append([datetime(2025, 3, 1), datetime(2025, 3, 1), "Client perdu", "Fournisseur B", 40, 5, 4])
        transactions.append([datetime(2025, 6, 1), datetime(2025, 6, 1), "Client actif", "Fournisseur A", 60, 5, 6])
        transactions.append([datetime(2026, 1, 1), datetime(2026, 1, 1), "Client actif", "Fournisseur A", 80, 5, 8])
        transactions.append([datetime(2026, 6, 1), datetime(2026, 6, 1), "Client actif", "Fournisseur B", 120, 5, 12])
        transactions.append([datetime(2026, 7, 1), datetime(2026, 7, 1), "Prospect planifié", "Fournisseur A", 200, 5, 20])

        objectives = workbook.create_sheet("Objectifs 2027")
        objectives["B5"] = 2027
        objectives["B8"] = 0.25
        objectives["B10"] = 1000
        objectives["B11"] = 100
        objectives["A19"] = "Fournisseur"
        objectives["F19"] = "Objectif CA"
        objectives["H19"] = "Objectif commissions"
        objectives["A20"] = "Fournisseur A"
        objectives["B20"] = 50
        objectives["F20"] = 600
        objectives["H20"] = 60
        objectives["A21"] = "Nouveaux fournisseurs / prospection"
        objectives["F21"] = 100
        objectives["H21"] = 10
        objectives["A41"] = "Mois"
        objectives["C41"] = "Objectif CA"
        objectives["D41"] = "Objectif commissions"
        objectives["E41"] = "Objectif cumulé"
        objectives["A42"] = datetime(2027, 1, 1)
        objectives["C42"] = 90
        objectives["D42"] = 9
        objectives["E42"] = 9

        cashflow = workbook.create_sheet("Suivi Mensuel")
        cashflow.append(
            ["Mois", "Date", "CA encaissé (€)", "Cotisations Urssaf (21,2%)", "Formation pro (0,1%)", "Frais pro (€)", "Revenu net (€)"]
        )
        cashflow.append([datetime(2026, 1, 1), datetime(2026, 1, 31), 100, 21, 1, 5, 73])
        cashflow.append([datetime(2027, 1, 1), datetime(2027, 1, 31), 500, 100, 1, 20, 379])

        alerts = workbook.create_sheet("Alertes primordiales")
        alerts.append(["Événement clé", "Date cible", "Fréquence", "Formule d'alerte", "État"])
        alerts.append(["Déclaration URSSAF", datetime(2026, 6, 30), "Mensuelle", "🔔 À envoyer", "—"])

        reconciliation = workbook.create_sheet("Rapprochement bancaire")
        reconciliation["A4"] = "Période de test"
        reconciliation["B4"] = 100
        reconciliation["B5"] = 75
        reconciliation["B6"] = 25

        workbook.save(self.root / "budget final.xlsx")
        workbook.close()

        result = BudgetDashboardBuilder(self.root, date(2026, 6, 15)).build()

        self.assertTrue(result["available"])
        self.assertEqual(result["period"]["actual_year"], 2026)
        self.assertEqual(result["period"]["cutoff_month"], 6)
        self.assertEqual(result["kpis"]["revenue"], 200)
        self.assertEqual(result["kpis"]["commission"], 20)
        self.assertEqual(result["kpis"]["revenue_change_pct"], 100)
        self.assertEqual(result["pipeline"]["dated_rows"], 1)
        self.assertEqual(result["pipeline"]["revenue"], 200)
        self.assertEqual(result["supplier_targets"][0]["target_revenue"], 600)
        self.assertEqual(result["profitability"]["cashflow"]["net_income"], 73)
        self.assertEqual(result["profitability"]["bank_reconciliation"]["unreconciled"], 25)
        self.assertIn("Client perdu", [item["client"] for item in result["opportunities"]])
        self.assertFalse(result["pipeline"]["has_stages"])
        self.assertFalse(result["data_quality"]["products_available"])

    def test_reports_missing_budget_workbook(self):
        result = BudgetDashboardBuilder(self.root, date(2026, 6, 15)).build()
        self.assertFalse(result["available"])
        self.assertIn("Aucun classeur", result["message"])


if __name__ == "__main__":
    unittest.main()
