from fastapi import APIRouter
from pydantic import BaseModel

from backend.ai.ollama_client import OllamaClient
from backend.core.brain.nova_brain import NovaBrain

from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)

router = APIRouter()

ollama = OllamaClient()

brain = NovaBrain()

VAULT_PATH = "vault"


class BrainQuestion(BaseModel):

    question: str


@router.get("/brain/status")
def brain_status():

    return {
        "brain": "online",
        "model": ollama.model,
    }


@router.post("/brain/ask")
def ask_brain(payload: BrainQuestion):

    answer = ollama.generate(
        prompt=payload.question,
        system_prompt="""
Tu es NOVA Brain.

Tu es un chef des ventes IA.

Tu transformes toujours un problème en action.

Tu proposes des recommandations concrètes.

Tu réponds en français.
""",
    )

    return {
        "question": payload.question,
        "answer": answer,
    }


@router.get("/brain/analyze")
def analyze_brain():

    memory = (
        UniversalMemoryBuilderV3(
            VAULT_PATH
        ).build()
    )

    analysis = brain.analyze(
        memory
    )

    return analysis