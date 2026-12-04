"""
Tri des messages : professionnel ou prive, urgent ou non.

Le moteur N'INVENTE PAS le statut d'un mail : il applique les
regles que l'utilisateur a declarees dans l'interface, rangees
dans la configuration de son espace de travail.

    domains_pro   : gsa88.fr, drink-eat.fr, ...
    domains_perso : gmail.com, orange.fr, ...
    known_pro     : adresses completes toujours professionnelles
    known_perso   : adresses completes toujours privees
    urgent_words  : mots qui rendent un mail urgent

Sans regle, le moteur se tait : il ne classe rien plutot que de se
tromper. Un mail non classe porte la valeur "inconnu".
"""

import re
import unicodedata
from typing import Any
from typing import Dict
from typing import List

from backend.core.storage.workspace import (
    Workspace,
)


class MailClassifier:

    CONFIG_NAME = "mail.json"

    DEFAULT_URGENT = (
        "urgent",
        "urgence",
        "des maintenant",
        "au plus vite",
        "avant ce soir",
        "relance",
        "impaye",
        "echeance",
        "deadline",
        "rupture",
        "penurie",
        "erreur",
        "probleme",
        "annulation",
        "annule",
        "report",
        "confirmer",
        "validation",
        "signature",
        "facture",
    )

    def __init__(self):

        self.workspace = (
            Workspace.current()
        )

        self.config = self._load()

    def _load(self) -> Dict[str, Any]:

        default = {
            "domains_pro": [],
            "domains_perso": [],
            "known_pro": [],
            "known_perso": [],
            "urgent_words": list(
                self.DEFAULT_URGENT
            ),
        }

        stored = self.workspace.read_config(
            self.CONFIG_NAME,
            default={},
        )

        for key in default:

            if isinstance(
                stored.get(key),
                list,
            ):

                default[key] = [
                    str(value).strip().lower()
                    for value in stored[key]
                    if str(value).strip()
                ]

        return default

    def save(
        self,
        payload: Dict[str, Any],
    ) -> bool:

        saved = self.workspace.write_config(
            self.CONFIG_NAME,
            {
                key: payload.get(key, [])
                for key in (
                    "domains_pro",
                    "domains_perso",
                    "known_pro",
                    "known_perso",
                    "urgent_words",
                )
            },
        )

        if saved:

            self.config = self._load()

        return saved

    #
    # --------------------------------------------------
    # Normalisation

    def _normalize(
        self,
        text: Any,
    ) -> str:

        value = str(text or "").lower()

        value = unicodedata.normalize(
            "NFKD",
            value,
        )

        return "".join(
            c for c in value
            if not unicodedata.combining(c)
        )

    def _domain(
        self,
        address: str,
    ) -> str:

        match = re.search(
            r"@([\w.\-]+)",
            str(address or ""),
        )

        if not match:
            return ""

        return match.group(1).lower().strip(".")

    #
    # --------------------------------------------------
    # Classification

    def classify(
        self,
        address: str,
    ) -> str:

        mail = str(address or "").strip().lower()

        if not mail:

            return "inconnu"

        for token in (
            self.config.get("known_pro")
            or []
        ):

            if token and token in mail:

                return "pro"

        for token in (
            self.config.get("known_perso")
            or []
        ):

            if token and token in mail:

                return "perso"

        domain = self._domain(mail)

        if not domain:

            return "inconnu"

        for candidate in (
            self.config.get("domains_pro")
            or []
        ):

            if (
                domain == candidate
                or domain.endswith(
                    "." + candidate
                )
            ):

                return "pro"

        for candidate in (
            self.config.get("domains_perso")
            or []
        ):

            if (
                domain == candidate
                or domain.endswith(
                    "." + candidate
                )
            ):

                return "perso"

        return "inconnu"

    def is_urgent(
        self,
        subject: str,
        body: str = "",
    ) -> bool:

        haystack = self._normalize(
            f"{subject or ''} {body or ''}"
        )

        if not haystack.strip():

            return False

        for word in (
            self.config.get("urgent_words")
            or []
        ):

            if word and word in haystack:

                return True

        return False

    def classify_many(
        self,
        messages: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:

        result = []

        for message in messages or []:

            enriched = dict(message)

            enriched["scope"] = self.classify(
                message.get("from", "")
            )

            enriched["urgent"] = self.is_urgent(
                message.get("subject", ""),
                message.get("body", ""),
            )

            result.append(enriched)

        return result

    def urgent_only(
        self,
        messages: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:

        return [
            message
            for message in self.classify_many(
                messages
            )
            if message["urgent"]
            and message["scope"] != "perso"
        ]
