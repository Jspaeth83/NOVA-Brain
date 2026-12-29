import json
import math
from pathlib import Path
from typing import Any
from typing import Mapping

from backend.core.storage.app_paths import AppPaths


CONFIG_NAME = "analysis_thresholds.json"

PERCENTAGE_FIELDS = (
    "supplier_dependency_warning_pct",
    "supplier_dependency_critical_pct",
    "client_concentration_warning_pct",
    "client_concentration_critical_pct",
)

MONTH_FIELDS = (
    "inactive_months_warning",
    "inactive_months_critical",
)


def empty_analysis_thresholds() -> dict[str, Any]:
    return {
        **{field: None for field in PERCENTAGE_FIELDS},
        **{field: None for field in MONTH_FIELDS},
    }


def validate_analysis_thresholds(
    values: Mapping[str, Any],
) -> dict[str, Any]:
    if not isinstance(values, Mapping):
        raise ValueError("Les seuils d’analyse doivent être un objet.")

    result = empty_analysis_thresholds()

    for field in PERCENTAGE_FIELDS:
        raw = values.get(field)
        if raw is None or raw == "":
            continue
        if isinstance(raw, bool):
            raise ValueError(f"{field} doit être un nombre.")
        try:
            value = float(raw)
        except (TypeError, ValueError, OverflowError) as error:
            raise ValueError(f"{field} doit être un nombre.") from error
        if not math.isfinite(value) or not 0 <= value <= 100:
            raise ValueError(f"{field} doit être compris entre 0 et 100.")
        result[field] = value

    for field in MONTH_FIELDS:
        raw = values.get(field)
        if raw is None or raw == "":
            continue
        if isinstance(raw, bool):
            raise ValueError(f"{field} doit être un nombre de mois entier.")
        try:
            value = int(raw)
        except (TypeError, ValueError, OverflowError) as error:
            raise ValueError(f"{field} doit être un nombre de mois entier.") from error
        if value < 1 or value > 120 or str(value) != str(raw):
            raise ValueError(f"{field} doit être compris entre 1 et 120 mois.")
        result[field] = value

    for prefix in ("supplier_dependency", "client_concentration", "inactive_months"):
        warning = result[f"{prefix}_warning_pct"] if prefix != "inactive_months" else result["inactive_months_warning"]
        critical = result[f"{prefix}_critical_pct"] if prefix != "inactive_months" else result["inactive_months_critical"]
        if warning is not None and critical is not None and critical < warning:
            raise ValueError(f"Le seuil critique {prefix} ne peut pas être inférieur au seuil d’alerte.")

    return result


def load_analysis_thresholds() -> dict[str, Any]:
    path: Path = AppPaths().config_file(CONFIG_NAME)
    if not path.exists():
        return empty_analysis_thresholds()
    try:
        values = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise RuntimeError("Les seuils d’analyse enregistrés sont illisibles.") from error
    try:
        return validate_analysis_thresholds(values)
    except ValueError as error:
        raise RuntimeError("Les seuils d’analyse enregistrés sont invalides.") from error


def save_analysis_thresholds(
    values: Mapping[str, Any],
) -> dict[str, Any]:
    validated = validate_analysis_thresholds(values)
    path: Path = AppPaths().config_file(CONFIG_NAME)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(validated, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError as error:
        raise OSError("Enregistrement des seuils d’analyse impossible.") from error
    return validated
