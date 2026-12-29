"""
Routes /translate : traduction locale des articles de veille.

L'interface declenche la traduction des articles non francophones
au fur et a mesure de leur affichage. L'original reste la reference.

    GET  /translate/status   le moteur local repond-il ?
    POST /translate          traduit un texte
"""

from fastapi import APIRouter
from pydantic import BaseModel

from backend.intelligence.translator import (
    Translator,
)

router = APIRouter()


class TranslateRequest(BaseModel):

    text: str

    source_lang: str = "en"

    target_lang: str = "fr"


@router.get("/translate/status")
def get_status():

    translator = Translator()

    available = translator.available()

    return {
        "available": available,
        "engine": "ollama",
        "base_url": translator.client.base_url,
        "model": translator.client.model,
        "models": (
            translator.models()
            if available
            else []
        ),
        "message": (
            "Traduction locale disponible."
            if available
            else (
                "Ollama ne repond pas. Les "
                "articles restent lisibles a "
                "leur source."
            )
        ),
    }


@router.post("/translate")
def post_translate(payload: TranslateRequest):

    return Translator().translate(
        payload.text,
        payload.source_lang,
        payload.target_lang,
    )
