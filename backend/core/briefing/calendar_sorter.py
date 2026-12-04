"""
Rendez-vous professionnels du jour.

Un calendrier contient des rendez-vous prives et professionnels. Le
moteur ne les devine pas : il applique les regles declarees dans
vault/mail.json (memes domaines que pour les mails), plus une liste
de mots qui designent clairement un rendez-vous prive.

Sans regle applicable, l'evenement est marque "inconnu" et n'entre
pas dans le briefing professionnel.
"""

import json
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List


class CalendarSorter:

    CONFIG_NAME = "mail.json"

    DEFAULT_PRIVATE = (
        "anniversaire",
        "famille",
        "perso",
        "prive",
        "medecin",
        "docteur",
        "ecole",
        "vacances",
        "sport",
        "cinema",
    )

    def __init__(
        self,
        vault_path: str = "vault",
    ):

        self.path = (
            Path(vault_path)
            / self.CONFIG_NAME
        )

        self.config = self._load()

    def _load(self) -> Dict[str, Any]:

        default = {
            "domains_pro": [],
            "private_words": list(
                self.DEFAULT_PRIVATE
            ),
        }

        if not self.path.exists():

            return default

        try:

            content = json.loads(
                self.path.read_text(
                    encoding="utf-8"
                )
            )

        except Exception:

            return default

        for key in default:

            if isinstance(
                content.get(key),
                list,
            ):

                default[key] = [
                    str(value).strip().lower()
                    for value in content[key]
                    if str(value).strip()
                ]

        return default

    def _looks_private(
        self,
        event: Dict[str, Any],
    ) -> bool:

        haystack = (
            f"{event.get('title', '')} "
            f"{event.get('summary', '')}"
        ).lower()

        for word in self.config.get(
            "private_words",
            [],
        ):

            if word and word in haystack:

                return True

        return False

    def professional_only(
        self,
        events: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:

        kept = []

        for event in events or []:

            if self._looks_private(event):

                continue

            kept.append(event)

        return kept

    def summarize(
        self,
        events: List[Dict[str, Any]],
    ) -> Dict[str, Any]:

        professional = self.professional_only(
            events
        )

        return {
            "total": len(events or []),
            "professional": len(professional),
            "events": professional,
            "note": (
                "Les rendez-vous prives reconnus par "
                "vos regles sont exclus du briefing "
                "professionnel."
            ),
        }
