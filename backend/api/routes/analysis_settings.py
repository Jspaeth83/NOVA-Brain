from typing import Optional

from fastapi import APIRouter
from fastapi import HTTPException
from pydantic import BaseModel
from pydantic import Field

from backend.intelligence.analysis_thresholds import (
    load_analysis_thresholds,
    save_analysis_thresholds,
)

router = APIRouter()


class AnalysisThresholdsPayload(BaseModel):
    supplier_dependency_warning_pct: Optional[float] = Field(default=None, ge=0, le=100)
    supplier_dependency_critical_pct: Optional[float] = Field(default=None, ge=0, le=100)
    client_concentration_warning_pct: Optional[float] = Field(default=None, ge=0, le=100)
    client_concentration_critical_pct: Optional[float] = Field(default=None, ge=0, le=100)
    inactive_months_warning: Optional[int] = Field(default=None, ge=1, le=120)
    inactive_months_critical: Optional[int] = Field(default=None, ge=1, le=120)


@router.get("/settings/analysis")
def get_analysis_settings():
    try:
        return load_analysis_thresholds()
    except RuntimeError as error:
        raise HTTPException(500, str(error)) from error


@router.post("/settings/analysis")
def post_analysis_settings(payload: AnalysisThresholdsPayload):
    try:
        return save_analysis_thresholds(payload.model_dump())
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    except OSError as error:
        raise HTTPException(500, str(error)) from error
