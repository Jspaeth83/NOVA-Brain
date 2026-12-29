"""Structured analysis of NOVA's budget workbook."""

import math
import re
import unicodedata
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Any

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

from backend.core.storage.workspace import Workspace


def _normalize(value: Any) -> str:
    text = unicodedata.normalize("NFKD", str(value or ""))
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        number = float(value)
        return number if math.isfinite(number) else None
    text = str(value).strip().replace("\u00a0", "").replace(" ", "")
    text = text.replace("€", "").replace("%", "")
    if not text or text.startswith("#"):
        return None
    if "," in text and "." in text:
        text = text.replace(".", "").replace(",", ".")
    elif "," in text:
        text = text.replace(",", ".")
    try:
        number = float(text)
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def _as_date(value: Any) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        text = value.strip()
        for pattern in ("%Y-%m-%d", "%d/%m/%Y", "%Y-%m", "%m/%Y"):
            try:
                parsed = datetime.strptime(text[:10], pattern)
                return parsed.date().replace(day=1) if pattern in ("%Y-%m", "%m/%Y") else parsed.date()
            except ValueError:
                continue
    return None


def _iso(value: date | None) -> str:
    return value.isoformat() if value else ""


def _rounded(value: float) -> float:
    return round(value, 2)


def _sum(rows: list[dict[str, Any]], field: str) -> float:
    return sum(float(row.get(field) or 0) for row in rows)


def _percentage_change(current: float, previous: float) -> float | None:
    if previous == 0:
        return None
    return _rounded((current - previous) / abs(previous) * 100)


def _month_header(columns: list[Any], aliases: dict[str, tuple[str, ...]]) -> dict[str, int]:
    normalized = [_normalize(value) for value in columns]
    return {
        role: next(
            (index for index, value in enumerate(normalized) if value in names),
            -1,
        )
        for role, names in aliases.items()
    }


class BudgetDashboardBuilder:
    """Reads the workbook's transaction, objectives, cash-flow, and alert sheets."""

    def __init__(
        self,
        documents_root: Path | None = None,
        as_of: date | None = None,
    ):
        self.documents_root = documents_root or Workspace.current().documents()
        self.as_of = as_of or date.today()

    def _find_workbook(self) -> Path | None:
        if not self.documents_root.exists():
            return None
        candidates = [
            path
            for path in self.documents_root.rglob("*")
            if path.is_file()
            and path.suffix.lower() in (".xlsx", ".xlsm")
            and "budget" in _normalize(path.stem)
        ]
        return max(candidates, key=lambda path: path.stat().st_mtime) if candidates else None

    def _sheet(self, workbook, requested: str):
        wanted = _normalize(requested)
        for name in workbook.sheetnames:
            if _normalize(name) == wanted or _normalize(name).startswith(wanted):
                return workbook[name]
        return None

    def build(self) -> dict[str, Any]:
        path = self._find_workbook()
        if path is None:
            return {
                "available": False,
                "message": "Aucun classeur Excel contenant « budget » n’a été trouvé dans les documents importés.",
            }

        try:
            workbook = load_workbook(path, data_only=True, read_only=True)
        except (OSError, ValueError, InvalidFileException) as error:
            return {
                "available": False,
                "source": path.name,
                "message": f"Le classeur n’a pas pu être lu ({type(error).__name__}).",
            }

        try:
            transactions, transaction_error = self._transactions(
                self._sheet(workbook, "Commissions sur CA par fourniss")
            )
            if transaction_error:
                return {
                    "available": False,
                    "source": path.name,
                    "message": transaction_error,
                }
            return self._build_dashboard(workbook, path, transactions)
        finally:
            workbook.close()

    def _transactions(self, sheet) -> tuple[list[dict[str, Any]], str]:
        if sheet is None:
            return [], "La feuille de détail « Commissions sur CA par fournisseur » est absente."

        rows = sheet.iter_rows(values_only=True)
        header = next(rows, ())
        columns = _month_header(
            list(header),
            {
                "date": ("date de commande", "date commande", "date"),
                "month": ("mois", "periode", "periode de vente"),
                "client": ("client", "clients", "acheteur"),
                "supplier": ("fournisseur", "fournisseurs", "supplier"),
                "revenue": ("ca brut", "ca ht", "chiffre d affaires", "ca"),
                "commission": ("commission", "commission euro", "commissions euro"),
            },
        )
        commission_amount_columns = [
            index
            for index, value in enumerate(header)
            if value is not None
            and "commission" in _normalize(value)
            and "%" not in str(value)
            and (
                "€" in str(value)
                or "eur" in _normalize(value)
                or "montant commission" in _normalize(value)
            )
        ]
        if commission_amount_columns:
            columns["commission"] = commission_amount_columns[0]
        required = ("date", "client", "supplier", "revenue", "commission")
        if any(columns[key] < 0 for key in required):
            return [], "Les colonnes client, fournisseur, date, CA ou commission sont absentes du registre."

        result = []
        for raw in rows:
            values = list(raw)
            client = str(values[columns["client"]] or "").strip()
            supplier = str(values[columns["supplier"]] or "").strip()
            transaction_date = _as_date(values[columns["date"]])
            if transaction_date is None and columns["month"] >= 0:
                transaction_date = _as_date(values[columns["month"]])
            revenue = _number(values[columns["revenue"]])
            commission = _number(values[columns["commission"]])
            if not transaction_date or not (client or supplier):
                continue
            if revenue is None and commission is None:
                continue
            result.append(
                {
                    "date": transaction_date,
                    "client": client or "Client non renseigné",
                    "supplier": supplier or "Fournisseur non renseigné",
                    "revenue": revenue or 0.0,
                    "commission": commission or 0.0,
                }
            )
        return result, ""

    def _build_dashboard(self, workbook, path: Path, transactions: list[dict[str, Any]]) -> dict[str, Any]:
        realized = [row for row in transactions if row["date"] <= self.as_of]
        future = [row for row in transactions if row["date"] > self.as_of]
        available_years = [row["date"].year for row in realized]
        actual_year = self.as_of.year if self.as_of.year in available_years else max(available_years, default=self.as_of.year)
        current_rows = [row for row in realized if row["date"].year == actual_year]
        cutoff_month = max((row["date"].month for row in current_rows), default=12)
        previous_year = actual_year - 1
        previous_rows = [
            row for row in realized
            if row["date"].year == previous_year and row["date"].month <= cutoff_month
        ]
        current_rows = [row for row in current_rows if row["date"].month <= cutoff_month]

        targets = self._targets(self._sheet(workbook, "Objectifs 2027"))
        workbook_forecast = self._sheet(workbook, "Pilotage commercial")
        target_year = targets["year"] or actual_year + 1
        target_months = {row["month"]: row for row in targets["monthly"]}
        monthly = []
        for month in range(1, 13):
            current_month = [row for row in current_rows if row["date"].month == month]
            previous_month = [row for row in previous_rows if row["date"].month == month]
            target_month = target_months.get(month, {})
            monthly.append(
                {
                    "month": month,
                    "current_revenue": _rounded(_sum(current_month, "revenue")),
                    "previous_revenue": _rounded(_sum(previous_month, "revenue")),
                    "current_commission": _rounded(_sum(current_month, "commission")),
                    "previous_commission": _rounded(_sum(previous_month, "commission")),
                    "target_revenue": target_month.get("revenue"),
                    "target_commission": target_month.get("commission"),
                }
            )

        current_revenue = _sum(current_rows, "revenue")
        previous_revenue = _sum(previous_rows, "revenue")
        current_commission = _sum(current_rows, "commission")
        previous_commission = _sum(previous_rows, "commission")
        supplier_rows = self._rank_entities(current_rows, previous_rows, "supplier", current_revenue)
        client_rows = self._rank_entities(current_rows, previous_rows, "client", current_revenue)
        actual_limit = targets["supplier_share_limit"]
        alerts = self._alerts(self._sheet(workbook, "Alertes primordiales"))
        if supplier_rows and actual_limit is not None and supplier_rows[0]["share"] > actual_limit:
            alerts.insert(
                0,
                {
                    "title": f"Dépendance fournisseur : {supplier_rows[0]['name']}",
                    "detail": (
                        f"{supplier_rows[0]['share']:.1f} % du CA, au-dessus du seuil "
                        f"de {actual_limit:.1f} % du classeur."
                    ),
                    "due_date": "",
                    "level": "warning",
                    "source": "Transactions et seuil de l’onglet Objectifs",
                },
            )

        opportunities = []
        for client in client_rows:
            if client["previous_revenue"] > client["revenue"]:
                opportunities.append(
                    {
                        "client": client["name"],
                        "title": (
                            "Client sans commande enregistrée"
                            if client["revenue"] == 0
                            else "CA en baisse sur la période comparable"
                        ),
                        "detail": (
                            f"{actual_year} : {_rounded(client['revenue']):,.2f} € ; "
                            f"{previous_year} même période : "
                            f"{_rounded(client['previous_revenue']):,.2f} €."
                        ),
                        "revenue_at_risk": _rounded(
                            client["previous_revenue"] - client["revenue"]
                        ),
                        "last_order": client["last_order"],
                        "source": "Registre des commissions du classeur",
                    }
                )
        opportunities.sort(key=lambda row: row["revenue_at_risk"], reverse=True)

        return {
            "available": True,
            "source": path.name,
            "updated_at": datetime.fromtimestamp(path.stat().st_mtime).isoformat(timespec="seconds"),
            "as_of": self.as_of.isoformat(),
            "period": {
                "actual_year": actual_year,
                "comparison_year": previous_year,
                "cutoff_month": cutoff_month,
                "target_year": target_year,
            },
            "kpis": {
                "revenue": _rounded(current_revenue),
                "commission": _rounded(current_commission),
                "commission_rate": (
                    _rounded(current_commission / current_revenue * 100)
                    if current_revenue else 0.0
                ),
                "revenue_change": _rounded(current_revenue - previous_revenue),
                "revenue_change_pct": _percentage_change(current_revenue, previous_revenue),
                "commission_change": _rounded(current_commission - previous_commission),
                "commission_change_pct": _percentage_change(current_commission, previous_commission),
                "transaction_count": len(current_rows),
                "target_revenue": targets["revenue"],
                "target_commission": targets["commission"],
                "target_prospecting_revenue": targets["prospecting_revenue"],
                "target_prospecting_commission": targets["prospecting_commission"],
            },
            "forecast": {
                "year": actual_year,
                "months_elapsed": cutoff_month,
                "linear_revenue": (
                    _rounded(current_revenue / cutoff_month * 12)
                    if cutoff_month else None
                ),
                "linear_commission": (
                    _rounded(current_commission / cutoff_month * 12)
                    if cutoff_month else None
                ),
                "workbook_commission": (
                    _number(workbook_forecast["G7"].value)
                    if workbook_forecast is not None else None
                ),
                "method": (
                    "Projection au rythme moyen des mois renseignés; "
                    "elle ne modélise pas la saisonnalité."
                ),
            },
            "monthly": monthly,
            "suppliers": supplier_rows[:20],
            "clients": client_rows[:25],
            "opportunities": opportunities[:12],
            "pipeline": {
                "dated_rows": len(future),
                "revenue": _rounded(_sum(future, "revenue")),
                "commission": _rounded(_sum(future, "commission")),
                "has_stages": False,
                "message": (
                    "Le classeur ne contient pas d’étapes ni de probabilités CRM. "
                    "Les objectifs de prospection sont présentés séparément; ils ne sont pas assimilés "
                    "à des opportunités signées."
                ),
            },
            "supplier_targets": targets["suppliers"],
            "profitability": self._profitability(
                self._sheet(workbook, "Suivi Mensuel"),
                actual_year,
                self._sheet(workbook, "Rapprochement bancaire"),
            ),
            "alerts": alerts[:12],
            "data_quality": {
                "products_available": False,
                "opportunity_stages_available": False,
                "transaction_rows": len(transactions),
                "message": (
                    "Le registre contient des ventes par client et fournisseur, mais pas de lignes produit "
                    "ni d’étapes CRM. NOVA n’invente pas ces répartitions."
                ),
            },
        }

    def _targets(self, sheet) -> dict[str, Any]:
        result = {
            "year": None,
            "revenue": None,
            "commission": None,
            "supplier_share_limit": None,
            "prospecting_revenue": None,
            "prospecting_commission": None,
            "monthly": [],
            "suppliers": [],
        }
        if sheet is None:
            return result
        result["year"] = int(_number(sheet["B5"].value) or 0) or None
        result["revenue"] = _number(sheet["B10"].value)
        result["commission"] = _number(sheet["B11"].value)
        result["supplier_share_limit"] = _number(sheet["B8"].value)
        if result["supplier_share_limit"] is not None and result["supplier_share_limit"] > 1:
            result["supplier_share_limit"] /= 100
        result["supplier_share_limit"] = (
            _rounded(result["supplier_share_limit"] * 100)
            if result["supplier_share_limit"] is not None else None
        )

        for row in sheet.iter_rows(min_row=20, max_row=min(sheet.max_row, 38), values_only=True):
            name = str(row[0] or "").strip() if row else ""
            if not name or _normalize(name) == "total":
                continue
            revenue_goal = _number(row[5]) if len(row) > 5 else None
            commission_goal = _number(row[7]) if len(row) > 7 else None
            supplier = {
                "name": name,
                "reference_revenue": _number(row[1]) if len(row) > 1 else None,
                "target_revenue": revenue_goal,
                "target_commission": commission_goal,
            }
            result["suppliers"].append(supplier)
            if "prospection" in _normalize(name):
                result["prospecting_revenue"] = revenue_goal
                result["prospecting_commission"] = commission_goal

        for row in sheet.iter_rows(min_row=42, max_row=min(sheet.max_row, 53), values_only=True):
            month_date = _as_date(row[0] if row else None)
            if month_date is None:
                continue
            result["monthly"].append(
                {
                    "month": month_date.month,
                    "revenue": _number(row[2]) if len(row) > 2 else None,
                    "commission": _number(row[3]) if len(row) > 3 else None,
                    "cumulative_commission": _number(row[4]) if len(row) > 4 else None,
                }
            )
        return result

    def _rank_entities(
        self,
        current_rows: list[dict[str, Any]],
        previous_rows: list[dict[str, Any]],
        field: str,
        current_total: float,
    ) -> list[dict[str, Any]]:
        current: dict[str, dict[str, Any]] = defaultdict(
            lambda: {"revenue": 0.0, "commission": 0.0, "orders": 0, "suppliers": set()}
        )
        previous: dict[str, float] = defaultdict(float)
        latest: dict[str, date] = {}
        for row in current_rows:
            name = row[field]
            current[name]["revenue"] += row["revenue"]
            current[name]["commission"] += row["commission"]
            current[name]["orders"] += 1
            current[name]["suppliers"].add(row["supplier"])
            latest[name] = max(latest.get(name, row["date"]), row["date"])
        for row in previous_rows:
            previous[row[field]] += row["revenue"]
        for row in current_rows:
            latest[row[field]] = max(latest.get(row[field], row["date"]), row["date"])

        names = set(current) | set(previous)
        result = []
        for name in names:
            stats = current[name]
            revenue = stats["revenue"]
            prior = previous[name]
            result.append(
                {
                    "name": name,
                    "revenue": _rounded(revenue),
                    "commission": _rounded(stats["commission"]),
                    "orders": stats["orders"],
                    "average_order": _rounded(revenue / stats["orders"]) if stats["orders"] else 0.0,
                    "share": _rounded(revenue / current_total * 100) if current_total else 0.0,
                    "previous_revenue": _rounded(prior),
                    "change": _rounded(revenue - prior),
                    "change_pct": _percentage_change(revenue, prior),
                    "last_order": _iso(latest.get(name)),
                    "suppliers": sorted(stats["suppliers"], key=str.casefold),
                }
            )
        return sorted(result, key=lambda row: (row["revenue"], row["previous_revenue"]), reverse=True)

    def _profitability(self, monthly_sheet, year: int, reconciliation_sheet) -> dict[str, Any]:
        totals = {
            "collected_revenue": 0.0,
            "social_contributions": 0.0,
            "training_contribution": 0.0,
            "professional_expenses": 0.0,
            "net_income": 0.0,
        }
        populated = {key: False for key in totals}
        if monthly_sheet is not None:
            rows = monthly_sheet.iter_rows(values_only=True)
            header = list(next(rows, ()))
            columns = _month_header(
                header,
                {
                    "date": ("mois", "date"),
                    "collected_revenue": ("ca encaisse",),
                    "social_contributions": ("cotisations urssaf 21 2", "cotisations urssaf"),
                    "training_contribution": ("formation pro 0 1", "formation pro"),
                    "professional_expenses": ("frais pro",),
                    "net_income": ("revenu net",),
                },
            )
            for row in rows:
                if columns["date"] < 0 or columns["date"] >= len(row):
                    continue
                month = _as_date(row[columns["date"]])
                if month is None or month.year != year:
                    continue
                for key in totals:
                    index = columns[key]
                    if index < 0 or index >= len(row):
                        continue
                    value = _number(row[index])
                    if value is not None:
                        totals[key] += value
                        populated[key] = True
        cashflow = {
            key: _rounded(value) if populated[key] else None
            for key, value in totals.items()
        }

        bank = {"period": "", "registered_commissions": None, "bank_transfers": None, "unreconciled": None}
        if reconciliation_sheet is not None:
            bank = {
                "period": str(reconciliation_sheet["A4"].value or ""),
                "registered_commissions": _number(reconciliation_sheet["B4"].value),
                "bank_transfers": _number(reconciliation_sheet["B5"].value),
                "unreconciled": _number(reconciliation_sheet["B6"].value),
            }
        return {"cashflow": cashflow, "bank_reconciliation": bank}

    def _alerts(self, sheet) -> list[dict[str, Any]]:
        if sheet is None:
            return []
        result = []
        for row in sheet.iter_rows(min_row=2, values_only=True):
            if not row:
                continue
            title = str(row[0] or "").strip()
            if not title:
                continue
            detail = str(row[3] or "").strip() if len(row) > 3 else ""
            state = str(row[4] or "").strip() if len(row) > 4 else ""
            message = detail if detail and _normalize(detail) not in ("", "n a") else state
            if not message or _normalize(message) in ("", "n a"):
                continue
            due_date = _iso(_as_date(row[1] if len(row) > 1 else None))
            result.append(
                {
                    "title": title,
                    "detail": message,
                    "due_date": due_date,
                    "level": "warning" if any(word in _normalize(message) for word in ("faire", "renouvel", "depasse", "obligatoire")) else "info",
                    "source": "Onglet Alertes primordiales",
                }
            )
        return result
