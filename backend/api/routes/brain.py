"""Local brain API. Model-generated content is always an unverified draft."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.ai.ollama_client import OllamaClient
from backend.ai.grounded_qa import answer_with_evidence
from backend.ai.business_context import enrich_analysis
from backend.core.brain.nova_brain import NovaBrain
from backend.core.memory.memory_cache import MemoryCache

router = APIRouter()
ollama = OllamaClient()
brain = NovaBrain()


class BrainQuestion(BaseModel):
    question: str = Field(min_length=1, max_length=1500)


@router.get("/brain/status")
def brain_status():
    return {"brain": "configured", "model": ollama.model, "model_runtime_verified": False}


@router.post("/brain/ask")
def ask_brain(payload: BrainQuestion):
    try:
        memory = MemoryCache.memory()
        analysis = enrich_analysis(brain.analyze(memory), memory)
        return {"question": payload.question, **answer_with_evidence(payload.question, analysis, ollama)}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Moteur d'analyse indisponible. Vérifiez Ollama et les documents importés.") from exc


@router.get("/brain/analyze")
def analyze_brain():
    return brain.analyze(MemoryCache.memory())
