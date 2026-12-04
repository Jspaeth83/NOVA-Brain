"""
Veille metier : signaux de marche croises avec les donnees NOVA.

Principe :

    1. on lit les flux RSS declares dans vault/veille.json ;
    2. on retient les articles qui portent un mot-cle metier ;
    3. on croise chaque article avec les fournisseurs, maisons et
       clients reellement presents dans la memoire ;
    4. quand un article concerne une marque que l'utilisateur
       represente, le signal remonte en priorite.

Gratuit, sans cle API. Aucune donnee n'est inventee : un flux qui
ne repond pas est trace, et un article n'est jamais presente comme
un fait plus precis que ce que sa source dit.
"""

import json
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List

from backend.intelligence.feed_reader import (
    FeedReader,
)


class MarketWatch:

    CONFIG_NAME = "veille.json"

    MAX_PER_SOURCE = 40

    MAX_SIGNALS = 25

    DEFAULT_CONFIG = {
        "sources": [
            {
                "name": "Rayon Boissons",
                "url": "https://www.rayon-boissons.com/rss",
                "category": "boissons",
            },
            {
                "name": "LSA Conso",
                "url": "https://www.lsa-conso.fr/rss.xml",
                "category": "distribution",
            },
            {
                "name": "Vitisphère",
                "url": "https://www.vitisphere.com/rss",
                "category": "vin",
            },
            {
                "name": "Vins de Bourgogne",
                "url": "https://www.vins-bourgogne.fr/rss",
                "category": "vin",
            },
            {
                "name": "Jebosseengrandedistribution",
                "url": (
                    "https://www.jebosseengrandedistribution.fr/feed"
                ),
                "category": "grande distribution",
            },
        ],
        "keywords": [
            "energisante",
            "energy drink",
            "monster",
            "red bull",
            "gin",
            "cremant",
            "effervescent",
            "biere",
            "spiritueux",
            "grande distribution",
            "gms",
            "rayon",
            "lancement",
            "nouveaute",
            "hausse",
            "recul",
            "tendance",
            "prix",
            "promotion",
            "referencement",
        ],
    }

    def __init__(
        self,
        vault_path: str = "vault",
    ):

        self.vault_path = vault_path

        self.path = (
            Path(vault_path)
            / self.CONFIG_NAME
        )

        self.reader = FeedReader()

        self.config = self._load_config()

    #
    # --------------------------------------------------
    # Configuration

    def _load_config(self) -> Dict[str, Any]:

        if not self.path.exists():
            return dict(self.DEFAULT_CONFIG)

        try:

            content = json.loads(
                self.path.read_text(
                    encoding="utf-8"
                )
            )

        except Exception:

            return dict(self.DEFAULT_CONFIG)

        config = dict(self.DEFAULT_CONFIG)

        if isinstance(content.get("sources"), list):

            config["sources"] = [
                entry
                for entry in content["sources"]
                if isinstance(entry, dict)
                and entry.get("url")
            ]

        if isinstance(content.get("keywords"), list):

            config["keywords"] = [
                str(word).lower()
                for word in content["keywords"]
                if str(word).strip()
            ]

        if isinstance(
            content.get("max_signals"),
            int,
        ):

            config["max_signals"] = (
                content["max_signals"]
            )

        return config

    def template(self) -> Dict[str, Any]:

        return dict(self.DEFAULT_CONFIG)

    #
    # --------------------------------------------------
    # Filtrage

    def _matches(
        self,
        article: Dict[str, Any],
        keywords: List[str],
    ) -> List[str]:

        haystack = (
            f"{article.get('title', '')} "
            f"{article.get('summary', '')}"
        ).lower()

        if not haystack.strip():
            return []

        found = []

        for word in keywords:

            if word and word in haystack:

                found.append(word)

        return found

    def _mentions(
        self,
        article: Dict[str, Any],
        names: List[str],
    ) -> List[str]:

        haystack = (
            f"{article.get('title', '')} "
            f"{article.get('summary', '')}"
        ).lower()

        if not haystack.strip():
            return []

        found = []

        for name in names or []:

            if not name or len(name) < 3:
                continue

            if name.lower() in haystack:

                found.append(name)

        return found

    #
    # --------------------------------------------------
    # Collecte

    def collect(
        self,
        suppliers: List[str] = None,
        houses: List[str] = None,
        clients: List[str] = None,
    ) -> Dict[str, Any]:

        keywords = [
            str(word).lower()
            for word in self.config.get(
                "keywords",
                [],
            )
        ]

        suppliers = suppliers or []

        houses = houses or []

        clients = clients or []

        self.reader.errors = []

        signals: List[
            Dict[str, Any]
        ] = []

        tested = []

        failed = []

        for source in self.config.get(
            "sources",
            [],
        ):

            url = source.get("url", "")

            name = source.get(
                "name",
                url,
            )

            if not url:
                continue

            articles = self.reader.fetch(url)

            if not articles:

                failed.append(name)

                continue

            tested.append(name)

            for article in articles[
                : self.MAX_PER_SOURCE
            ]:

                words = self._matches(
                    article,
                    keywords,
                )

                if not words:
                    continue

                mentioned = self._mentions(
                    article,
                    suppliers,
                )

                related_houses = self._mentions(
                    article,
                    houses,
                )

                related_clients = self._mentions(
                    article,
                    clients,
                )

                signals.append(
                    {
                        "title": article[
                            "title"
                        ],
                        "link": article[
                            "link"
                        ],
                        "date": article[
                            "date"
                        ],
                        "summary": article[
                            "summary"
                        ],
                        "source": name,
                        "category": source.get(
                            "category",
                            "",
                        ),
                        "keywords": words,
                        "suppliers": mentioned,
                        "houses": related_houses,
                        "clients": (
                            related_clients
                        ),
                        "our_business": bool(
                            mentioned
                            or related_houses
                            or related_clients
                        ),
                    }
                )

        signals.sort(
            key=lambda item: (
                item["our_business"],
                item["date"],
            ),
            reverse=True,
        )

        limit = int(
            self.config.get(
                "max_signals",
                self.MAX_SIGNALS,
            )
        )

        kept = signals[:limit]

        for index, signal in enumerate(
            kept,
            start=1,
        ):

            signal["rank"] = index

        return {
            "signals": kept,
            "total": len(signals),
            "our_business": len(
                [
                    item
                    for item in signals
                    if item["our_business"]
                ]
            ),
            "sources_tested": tested,
            "sources_failed": failed,
            "errors": list(
                self.reader.errors
            ),
            "keywords": keywords,
            "note": (
                "Veille sur flux RSS publics, "
                "sans cle API. Les articles "
                "sont restitues tels que "
                "leurs sources les publient : "
                "NOVA n'interprete pas un "
                "signal, il le rapproche de "
                "vos fournisseurs et clients."
            ),
        }
