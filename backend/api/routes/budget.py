from fastapi import APIRouter

from backend.core.analytics.budget_dashboard import (
    BudgetDashboardBuilder,
)

router = APIRouter()


@router.get("/budget")
def get_budget_dashboard():
    return BudgetDashboardBuilder().build()
