import requests
from typing import Optional


class OllamaClient:
    """
    Client de communication avec Ollama.
    Utilisé par NOVA Brain pour interroger Qwen localement.
    """

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "qwen2.5:7b",
    ):
        self.base_url = base_url
        self.model = model

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2,
    ) -> str:
        """
        Envoie un prompt à Ollama et retourne la réponse.
        """

        full_prompt = prompt

        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"

        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }

        response = requests.post(
            f"{self.base_url}/api/generate",
            json=payload,
            timeout=120,
        )

        response.raise_for_status()

        data = response.json()

        return data.get("response", "").strip()


if __name__ == "__main__":
    client = OllamaClient()

    question = (
        "Tu es NOVA Brain. "
        "Réponds uniquement : NOVA BRAIN OPERATIONNEL"
    )

    answer = client.generate(question)

    print()
    print("===================================")
    print(answer)
    print("===================================")
    print()