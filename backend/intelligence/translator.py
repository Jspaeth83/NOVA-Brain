"""
Traduction a la demande, par le moteur local de NOVA.

PRINCIPE : l'original fait foi. NOVA n'affiche jamais une traduction
a la place du texte source. L'utilisateur garde l'article d'origine,
son lien vers le media, et demande la traduction s'il la veut.

AUCUNE CLE, AUCUN COUT : la traduction passe par Ollama, deja
installe sur la machine. Si Ollama ne repond pas, NOVA le dit et
n'invente rien : le lien vers la source reste disponible.
"""

from typing import Any
from typing import Dict
from typing import List

from backend.ai.ollama_client import (
    OllamaClient,
)


class Translator:

    """Traduction local, via Ollama."""

    SYSTEM = (
        "Tu es un traducteur professionnel de la presse "
        "specialisee. Tu traduis en francais, sans commentaire, "
        "sans introduction, sans note. Tu conserves les noms "
        "propres, les marques et les chiffres tels quels. Tu "
        "rends uniquement le texte traduit."
    )

    SUPPORTED = ("en", "es", "it", "de", "pt", "nl")

    MAX_CHARS = 1200

    def __init__(self, client=None):

        self.client = client or OllamaClient()

    def available(self) -> bool:

        """Ollama repond-il ?"""

        import urllib.error
        import urllib.request

        try:

            with urllib.request.urlopen(
                f"{self.client.base_url}/api/tags",
                timeout=3,
            ) as response:

                return response.status == 200

        except (
            urllib.error.URLError,
            OSError,
        ):

            return False

    def models(self) -> List[str]:

        import json
        import urllib.error
        import urllib.request

        try:

            with urllib.request.urlopen(
                f"{self.client.base_url}/api/tags",
                timeout=5,
            ) as response:

                payload = json.loads(
                    response.read().decode("utf-8")
                )

        except Exception:

            return []

        return [
            str(item.get("name", ""))
            for item in payload.get("models", [])
            if item.get("name")
        ]

    def _clean(self, text: str) -> str:

        result = str(text or "").strip()

        for prefix in (
            "Traduction :",
            "Traduction:",
            "Voici la traduction :",
        ):

            if result.startswith(prefix):

                result = result[
                    len(prefix) :
                ].strip()

        return result

    def translate(
        self,
        text: str,
        source_lang: str = "en",
        target_lang: str = "fr",
    ) -> Dict[str, Any]:

        original = str(text or "").strip()

        if not original:

            return {
                "success": False,
                "message": "Texte vide.",
            }

        lang = str(source_lang or "").lower()

        if lang == target_lang:

            return {
                "success": True,
                "translated": original,
                "note": (
                    "Texte deja en "
                    f"{target_lang}."
                ),
            }

        if lang and lang not in self.SUPPORTED:

            return {
                "success": False,
                "message": (
                    "Langue non prise en charge : "
                    f"{lang}"
                ),
            }

        if not self.available():

            return {
                "success": False,
                "message": (
                    "Moteur de traduction "
                    "indisponible : Ollama ne "
                    "repond pas sur "
                    f"{self.client.base_url}. "
                    "L'article reste lisible "
                    "a sa source."
                ),
            }

        prompt = (
            f"Traduis ce texte du {lang} vers "
            f"le {target_lang}. Reponds uniquement par "
            "la traduction.\n\n"
            + original[: self.MAX_CHARS]
        )

        try:

            result = self.client.generate(
                prompt=prompt,
                system_prompt=self.SYSTEM,
                temperature=0.1,
            )

        except Exception as error:

            return {
                "success": False,
                "message": (
                    "Traduction impossible : "
                    f"{type(error).__name__}"
                ),
            }

        translated = self._clean(result)

        if not translated:

            return {
                "success": False,
                "message": (
                    "Le moteur n'a rien rendu."
                ),
            }

        return {
            "success": True,
            "translated": translated,
            "original": original,
            "source_lang": lang,
            "target_lang": target_lang,
            "model": self.client.model,
        }
