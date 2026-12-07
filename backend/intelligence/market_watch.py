"""
Veille metier : signaux de marche croises avec les donnees NOVA.

NEUTRE : aucun mot-cle d'activite n'est code en dur. Les mots-cles
viennent de config/veille.json (renseigne par l'utilisateur) et des
noms de fournisseurs trouves dans SES documents.

VEILLE SECTORIELLE : si l'utilisateur a declare des rayons, NOVA
lit les sources correspondantes du catalogue sectoriel, francaises
et anglophones, en appliquant le filtre de rubrique propre a
chaque rayon.

TRAcABILITE : chaque signal porte le lien de l'article d'origine,
la page du media, sa langue et un drapeau de traduction possible.
L'utilisateur remonte toujours a la source : NOVA restitue, il
n'interprete pas.

Gratuit, sans cle API.
"""

import re
from typing import Any
from typing import Dict
from typing import List

from backend.core.storage.workspace import (
    Workspace,
)
from backend.intelligence.feed_reader import (
    FeedReader,
)
from backend.intelligence.sector_catalog import (
    SectorCatalog,
)


class MarketWatch:

    CONFIG_NAME = "veille.json"

    MAX_PER_SOURCE = 40

    MAX_SIGNALS = 25

    MAX_WORKERS = 6

    FRENCH = "fr"

    DEFAULT_SOURCES = (
        {
            "name": "LSA Conso",
            "url": (
                "https://www.lsa-conso.fr"
                "/arc/outboundfeeds/rss/"
            ),
            "lang": "fr",
            "status": "verifie",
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
            "sectors": [],
            "max_signals": self.MAX_SIGNALS,
        }

        if isinstance(stored.get("sectors"), list):

            config["sectors"] = [
                str(key).strip().lower()
                for key in stored["sectors"]
                if str(key).strip()
                and SectorCatalog.get(key) is not None
            ]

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

    #
    # --------------------------------------------------
    # Rayons

    def set_sectors(self, keys: List[str]) -> bool:

        cleaned = [
            str(key).strip().lower()
            for key in keys or []
            if str(key).strip()
            and SectorCatalog.get(key) is not None
        ]

        payload: Dict[str, Any] = {
            "sectors": cleaned,
            "keywords": self.config.get("keywords", []),
            "max_signals": self.config.get(
                "max_signals", self.MAX_SIGNALS
            ),
        }

        saved = self.workspace.write_config(
            self.CONFIG_NAME, payload
        )

        if saved:

            self.config = self._load_config()

        return saved

    def active_sources(self) -> List[Dict[str, Any]]:

        sectors = self.config.get("sectors") or []

        if sectors:

            return SectorCatalog.sources_for(
                sectors
            )

        return list(
            self.config.get("sources")
            or self.DEFAULT_SOURCES
        )

    def save_config(self, sources=None, keywords=None) -> bool:

        payload: Dict[str, Any] = {
            "sectors": self.config.get("sectors", []),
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

    #
    # --------------------------------------------------
    # Lecture

    @staticmethod
    def _home_url(url: str) -> str:

        """
        Page d'accueil du media, deduite de l'adresse du flux. Sert
        de repli si un article n'a pas de lien exploitable.
        """

        match = re.match(
            r"^(https?://[^/]+)",
            str(url or ""),
        )

        if match:

            return match.group(1)

        return ""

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

    def _sector_filters(
        self,
        source: Dict[str, Any],
    ) -> List[str]:

        filters = source.get("filters") or []

        return [
            str(item)
            for item in filters
            if item
        ]

    def _passes_filter(
        self,
        article: Dict[str, Any],
        filters: List[str],
    ) -> bool:

        """
        Un article de LSA n'est retenu pour le rayon liquides que si
        son texte touche une des expressions du filtre. Sans filtre,
        l'article passe : le rayon n'est pas restreint.
        """

        if not filters:

            return True

        haystack = self._haystack(article)

        if not haystack.strip():

            return False

        for expr in filters:

            for word in str(expr).split("|"):

                token = word.strip().lower()

                if token and token in haystack:

                    return True

        return False

    #
    # --------------------------------------------------
    # Collecte

    def collect(
        self,
        suppliers: List[str] = None,
        houses: List[str] = None,
        clients: List[str] = None,
    ) -> Dict[str, Any]:

        from concurrent.futures import (
            ThreadPoolExecutor,
        )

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
            for entry in self.active_sources()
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

                    results[
                        source.get("name", source["url"])
                    ] = articles

                    errors.extend(found)

        signals: List[Dict[str, Any]] = []

        tested = []

        failed = []

        by_sector: Dict[str, int] = {}

        for source in sources:

            name = source.get("name", source["url"])

            articles = results.get(name)

            if not articles:

                failed.append(name)

                continue

            tested.append(name)

            sectors = source.get("sectors") or [
                source.get("sector", "")
            ]

            home = self._home_url(source["url"])

            lang = source.get("lang", self.FRENCH)

            filters = self._sector_filters(source)

            for article in articles[: self.MAX_PER_SOURCE]:

                if not self._passes_filter(
                    article, filters
                ):

                    continue

                words = self._matches(article, keywords)

                mentionned = self._mentions(
                    article, suppliers
                )

                related_houses = self._mentions(
                    article, houses
                )

                related_clients = self._mentions(
                    article, clients
                )

                if not words and not mentionned:

                    if not related_houses and not related_clients:

                        continue

                link = article.get("link", "")

                sector = sectors[0] if sectors else ""

                signals.append(
                    {
                        "title": article.get("title", ""),
                        "link": link,
                        "source_url": home,
                        "date": article.get("date", ""),
                        "summary": article.get("summary", ""),
                        "source": name,
                        "sector": sector,
                        "sectors": sectors,
                        "sector_label": (
                            SectorCatalog.label(sector)
                            if sector
                            else ""
                        ),
                        "lang": lang,
                        "translatable": (
                            lang != self.FRENCH
                        ),
                        "has_link": bool(link),
                        "keywords": words,
                        "suppliers": mentionned,
                        "houses": related_houses,
                        "clients": related_clients,
                        "our_business": bool(
                            mentionned
                            or related_houses
                            or related_clients
                        ),
                    }
                )

                for key in sectors:

                    if not key:

                        continue

                    by_sector[key] = (
                        by_sector.get(key, 0) + 1
                    )

        signals.sort(
            key=lambda item: (
                item["our_business"],
                item["date"],
            ),
            reverse=True,
        )

        kept = signals[
            : int(
                self.config.get(
                    "max_signals",
                    self.MAX_SIGNALS,
                )
            )
        ]

        for index, signal in enumerate(kept, start=1):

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
            "errors": errors,
            "keywords": keywords,
            "sectors": self.config.get(
                "sectors", []
            ),
            "by_sector": by_sector,
            "note": (
                "Veille sur flux RSS publics, sans cle API. "
                "Chaque signal renvoie a l'article d'origine : "
                "NOVA rapproche, il n'interprete pas."
            ),
        }
