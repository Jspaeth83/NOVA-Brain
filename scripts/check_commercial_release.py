"""Conservative release gate for NOVA Brain desktop commercialization.

This tool does not certify GDPR, AI Act, CRA or contract compliance.
It intentionally fails until independent evidence is recorded and verified.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "docs" / "compliance" / "release_evidence.json"
REQUIRED = (
    "seller_identity_and_activity", "legal_notices", "license_and_sales_terms",
    "privacy_notice_and_processing_register", "data_flow_and_subprocessors",
    "access_control_and_tenant_isolation_tests", "security_review_and_secrets_scan",
    "backup_and_restore_test", "third_party_licenses_and_model_rights",
    "ai_act_classification_and_transparency", "cra_applicability_and_vulnerability_process",
    "signed_installer_and_clean_machine_test", "legal_review",
)


def main() -> int:
    try:
        data = json.loads(REGISTER.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"BLOCKED: cannot read release evidence: {exc}")
        return 1
    controls = data.get("controls", {})
    blocked = []
    for name in REQUIRED:
        item = controls.get(name)
        if not isinstance(item, dict) or item.get("status") != "verified":
            blocked.append(f"{name}: not verified")
            continue
        evidence = item.get("evidence")
        reviewer = item.get("reviewer")
        date = item.get("reviewed_on")
        if not isinstance(evidence, str) or not evidence.strip() or not isinstance(reviewer, str) or not reviewer.strip() or not isinstance(date, str) or not date.strip():
            blocked.append(f"{name}: missing evidence, reviewer or date")
    if blocked:
        print("COMMERCIAL RELEASE BLOCKED")
        for issue in blocked:
            print(" -", issue)
        return 1
    print("Documentary gate passed. This is NOT a legal or security certification.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
