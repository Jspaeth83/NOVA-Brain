"""
Veille metier : signaux de marche croises avec les donnees NOVA.

NEUTRE : aucun mot-cle d'activite n'est code en dur. Les mots-cles
viennent de config/veille.json (renseigne par l'utilisateur) et des
noms de fournisseurs trouves dans SES documents. Sans configuration,
NOVA surveille uniquement des termes commerciaux generiques.

Gratuit, sans cle API.
"""

from typing import Any
from typing import Dict
from typing import List

from backend.core.storage.workspace import (
    Workspace,
)
from backend.intelligence.feed_reader import (
    FeedReader,
)


class MarketWatch:

    CONFIG_NAME = "veille.json"

    MAX_PER_SOURCE = 40

    MAX_SIGNALS = 25

    MAX_WORKERS = 6

    DEFAULT_SOURCES = (
        {
            "name": "LSA Conso",
            "url": "https://www.lsa-conso.fr/arc/outboundfeeds/rss/",
            "category": "grande distribution",
        },
    )

    DEFAULT_KEYWORDS = (
        "lancement",
        "nouveaute",
        "referencement",
        "promotion",
        "hausse",
        "recul",
        "tendance",
        "prix",
        "rupture",
    )

    def __init__(self, *_ignored):

        self.workspace = Workspace.current()

        self.reader = FeedReader()

        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:

        stored = self.workspace.read_config(
            self.CONFIG_NAME,
            default={},
        ) or {}

        config = {
            "sources": list(self.DEFAULT_SOURCES),
            "keywords": list(self.DEFAULT_KEYWORDS),
            "max_signals": self.MAX_SIGNALS,
        }

        if isinstance(stored.get("sources"), list):

            config["sources"] = [
                entry
                for entry in stored["sources"]
                if isinstance(entry, dict) and entry.get("url")
            ]

        if isinstance(stored.get("keywords"), list):

            config["keywords"] = [
                str(word).lower()
                for word in stored["keywords"]
                if str(word).strip()
            ]

        if isinstance(stored.get("max_signals"), int):

            config["max_signals"] = stored["max_signals"]

        return config

    def save_config(self, sources=None, keywords=None) -> bool:

        payload: Dict[str, Any] = {
            "sources": self.config.get("sources", []),
            "keywords": self.config.get("keywords", []),
            "max_signals": self.config.get(
                "max_signals", self.MAX_SIGNALS
            ),
        }

        if isinstance(sources, list):

            payload["sources"] = [
                entry
                for entry in sources
                if isinstance(entry, dict) and entry.get("url")
            ]

        if isinstance(keywords, list):

            payload["keywords"] = [
                str(word).strip()
                for word in keywords
                if str(word).strip()
            ]

        saved = self.workspace.write_config(
            self.CONFIG_NAME, payload
        )

        if saved:

            self.config = self._load_config()

        return saved

    def _haystack(self, article: Dict[str, Any]) -> str:

        return (
            f"{article.get('title', '')} "
            f"{article.get('summary', '')}"
        ).lower()

    def _matches(self, article, keywords: List[str]) -> List[str]:

        haystack = self._haystack(article)

        if not haystack.strip():
            return []

        return [w for w in keywords if w and w in haystack]

    def _mentions(self, article, names: List[str]) -> List[str]:

        haystack = self._haystack(article)

        if not haystack.strip():
            return []

        return [
            name
            for name in (names or [])
            if name and len(name) >= 3 and name.lower() in haystack
        ]

    def collect(
        self,
        suppliers: List[str] = None,
        houses: List[str] = None,
        clients: List[str] = None,
    ) -> Dict[str, Any]:

        from concurrent.futures import ThreadPoolExecutor

        keywords = [
            str(word).lower()
            for word in self.config.get("keywords", [])
        ]

        for supplier in suppliers or []:

            name = str(supplier).strip().lower()

            if len(name) >= 4 and name not in keywords:
                keywords.append(name)

        suppliers = suppliers or []
        houses = houses or []
        clients = clients or []

        sources = [
            entry
            for entry in self.config.get("sources", [])
            if entry.get("url")
        ]

        results: Dict[str, List[Dict[str, Any]]] = {}
        errors: List[str] = []

        def read(source):

            reader = FeedReader()

            articles = reader.fetch(source["url"])

            return source, articles, reader.errors

        if sources:

            with ThreadPoolExecutor(
                max_workers=self.MAX_WORKERS
            ) as pool:

                for source, articles, found in pool.map(
                    read, sources
                ):

                    results[source.get("name", source["url"])] = articles
                    errors.extend(found)

        signals: List[Dict[str, Any]] = []
        tested = []
        failed = []

        for source in sources:

            name = source.get("name", source["url"])

            articles = results.get(name)

            if not articles:
                failed.append(name)
                continue

            tested.append(name)

            for article in articles[: self.MAX_PER_SOURCE]:

                words = self._matches(article, keywords)

                if not words:
                    continue

                mentioned = self._mentions(article, suppliers)
                related_houses = self._mentions(article, houses)
                related_clients = self._mentions(article, clients)

                signals.append(
                    {
                        "title": article.get("title", ""),
                        "link": article.get("link", ""),
                        "date": article.get("date", ""),
                        "summary": article.get("summary", ""),
                        "source": name,
                        "category": source.get("category", ""),
                        "keywords": words,
                        "suppliers": mentioned,
                        "houses": related_houses,
                        "clients": related_clients,
                        "our_business": bool(
                            mentioned or related_houses or related_clients
                        ),
                    }
                )

        signals.sort(
            key=lambda item: (item["our_business"], item["date"]),
            reverse=True,
        )

        kept = signals[: int(self.config.get("max_signals", self.MAX_SIGNALS))]

        for index, signal in enumerate(kept, start=1):
            signal["rank"] = index

        return {
            "signals": kept,
            "total": len(signals),
            "our_business": len([s for s in signals if s["our_business"]]),
            "sources_tested": tested,
            "sources_failed": failed,
            "errors": errors,
            "keywords": keywords,
            "note": (
                "Veille sur flux RSS publics, sans cle API. "
                "Declarez vos propres mots-cles dans la "
                "configuration de la veille."
            ),
        }
