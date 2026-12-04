"""
Tri des messages : professionnel ou prive, urgent ou non.

Le moteur N'INVENTE PAS le statut d'un mail : il applique les
regles que l'utilisateur a declarees dans vault/mail.json.

    domains_pro   : gsa88.fr, drink-eat.fr, ...
    domains_perso : gmail.com, orange.fr, ...
    known_pro     : adresses completes toujours professionnelles
    known_perso   : adresses completes toujours privees
    urgent_words  : mots qui rendent un mail urgent

Sans fichier de configuration, le moteur se tait : il ne classe rien
plutot que de se tromper. Un mail non classe est marque "inconnu".
"""

import json
import re
import unicodedata
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List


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
            "domains_perso": [],
            "known_pro": [],
            "known_perso": [],
            "urgent_words": list(
                self.DEFAULT_URGENT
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

    def template(self) -> Dict[str, Any]:

        return {
            "domains_pro": [
                "gsa88.fr",
                "drink-eat.fr",
            ],
            "domains_perso": [
                "gmail.com",
                "orange.fr",
            ],
            "known_pro": [
                "prenom.nom@fournisseur.fr",
            ],
            "known_perso": [],
            "urgent_words": list(
                self.DEFAULT_URGENT
            ),
        }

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

        """
        Renvoie "pro", "perso" ou "inconnu".
        "inconnu" quand aucune regle ne s'applique :
        le moteur ne devine pas.
        """

        mail = str(address or "").strip().lower()

        if not mail:

            return "inconnu"

        if mail in self.config.get(
            "known_pro",
            [],
        ):

            return "pro"

        if mail in self.config.get(
            "known_perso",
            [],
        ):

            return "perso"

        domain = self._domain(mail)

        if not domain:

            return "inconnu"

        for candidate in self.config.get(
            "domains_pro",
            [],
        ):

            if (
                domain == candidate
                or domain.endswith(
                    "." + candidate
                )
            ):

                return "pro"

        for candidate in self.config.get(
            "domains_perso",
            [],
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

        for word in self.config.get(
            "urgent_words",
            [],
        ):

            if word and word in haystack:

                return True

        return False

    def classify_many(
        self,
        messages: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:

        """
        messages : liste de dict avec au moins
            "from", "subject" et eventuellement "body", "date".

        Renvoie la meme liste enrichie de "scope" (pro/perso/inconnu)
        et "urgent" (booleen).
        """

        result = []

        for message in messages or []:

            scope = self.classify(
                message.get("from", "")
            )

            urgent = self.is_urgent(
                message.get("subject", ""),
                message.get("body", ""),
            )

            enriched = dict(message)

            enriched["scope"] = scope

            enriched["urgent"] = urgent

            result.append(enriched)

        return result

    def urgent_only(
        self,
        messages: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:

        classified = self.classify_many(
            messages
        )

        return [
            message
            for message in classified
            if message["urgent"]
            and message["scope"] != "perso"
        ]
