import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from backend.core.storage.app_paths import AppPaths
from backend.intelligence.analysis_thresholds import (
    empty_analysis_thresholds,
    load_analysis_thresholds,
    save_analysis_thresholds,
    validate_analysis_thresholds,
)
from backend.intelligence.opportunity_detector import OpportunityDetector


class AnalysisThresholdTests(unittest.TestCase):
    def test_thresholds_are_empty_until_configured(self):
        thresholds = empty_analysis_thresholds()

        self.assertTrue(all(value is None for value in thresholds.values()))
        result = OpportunityDetector(thresholds).detect([
            SimpleNamespace(
                client="Client réel",
                supplier="Fournisseur réel",
                revenue=100,
                commission=5,
                period="2024-01",
            )
        ])

        self.assertEqual(result["revenue"], 100)
        self.assertEqual(result["supplier_dependency"][0]["share"], 100)
        self.assertEqual(result["risks"], [])

    def test_configured_thresholds_drive_risk_severity(self):
        thresholds = {
            "supplier_dependency_warning_pct": 50,
            "supplier_dependency_critical_pct": 70,
            "client_concentration_warning_pct": 50,
            "client_concentration_critical_pct": 70,
            "inactive_months_warning": 1,
            "inactive_months_critical": 3,
        }
        result = OpportunityDetector(thresholds).detect([
            SimpleNamespace(
                client="Client A",
                supplier="Fournisseur A",
                revenue=60,
                commission=3,
                period="2024-01",
            ),
            SimpleNamespace(
                client="Client B",
                supplier="Fournisseur B",
                revenue=40,
                commission=2,
                period="2024-03",
            ),
        ])

        alert_types = {
            (risk["type"], risk["severity"])
            for risk in result["risks"]
        }
        self.assertEqual(
            alert_types,
            {
                ("supplier_dependency", "eleve"),
                ("client_concentration", "eleve"),
                ("inactive_client", "eleve"),
            },
        )

    def test_critical_threshold_emits_critical_risk(self):
        result = OpportunityDetector({
            "supplier_dependency_critical_pct": 60,
        }).detect([
            SimpleNamespace(
                client="Client réel",
                supplier="Fournisseur réel",
                revenue=60,
                commission=3,
                period="2024-01",
            ),
            SimpleNamespace(
                client="Autre client",
                supplier="Autre fournisseur",
                revenue=40,
                commission=2,
                period="2024-02",
            ),
        ])

        supplier_risks = [
            risk for risk in result["risks"]
            if risk["type"] == "supplier_dependency"
        ]
        self.assertEqual(len(supplier_risks), 1)
        self.assertEqual(supplier_risks[0]["severity"], "critique")

    def test_critical_threshold_cannot_be_lower_than_warning(self):
        with self.assertRaises(ValueError):
            validate_analysis_thresholds({
                "supplier_dependency_warning_pct": 60,
                "supplier_dependency_critical_pct": 50,
            })

    def test_thresholds_persist_and_reload(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            config_path = Path(temporary_directory) / "analysis_thresholds.json"

            class TemporaryPaths:
                @staticmethod
                def config_file(_name):
                    return config_path

            with patch(
                "backend.intelligence.analysis_thresholds.AppPaths",
                return_value=TemporaryPaths(),
            ):
                saved = save_analysis_thresholds({
                    "supplier_dependency_warning_pct": 35,
                })
                loaded = load_analysis_thresholds()

        self.assertEqual(saved, loaded)
        self.assertEqual(loaded["supplier_dependency_warning_pct"], 35)
        self.assertIsNone(loaded["supplier_dependency_critical_pct"])


if __name__ == "__main__":
    unittest.main()
