"""
Veille metier : signaux de marche croises avec les donnees NOVA.

NEUTRE : aucun mot-cle d'activite n'est code en dur.

DEUX MODES DE LECTURE :

  - "filtre" : ne garde que les articles qui touchent un mot-cle,
    un fournisseur, une maison ou un client.
  - "tout"   : rend tout ce que les flux publient.

MOTS-CLES : la liste neutre remplace TOUT mot-cle trouve dans le
fichier. La version precedente les ajoutait a la suite, ce qui
laissait revenir les categories de produits ecrites par une
version anterieure de NOVA (noms de marques et de rayons propres
a une activite). Un fichier obsolete ne peut donc plus rien
ramener : ce qui compte pour l'utilisateur, ce sont ses rayons
et ses fournisseurs, pas une liste figee dans un fichier.

PERSISTANCE : chaque ecriture reprend la configuration COMPLETE.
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

    MAX_PER_SOURCE = 60

    MAX_SIGNALS = 200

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

    NEUTRAL_KEYWORDS = (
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

    EXTRA_KEYWORDS = (
        "marche",
        "rayon",
        "distribution",
        "fournisseur",
        "marge",
    )

    def __init__(self, *_ignored):

        self.workspace = Workspace.current()

        self.reader = FeedReader()

        self.config = self._load_config()

        self.last_error = ""

    #
    # --------------------------------------------------
    # Configuration

    def _load_config(self) -> Dict[str, Any]:

        stored = self.workspace.read_config(
            self.CONFIG_NAME,
            default={},
        ) or {}

        #
        # Les mots-cles sont TOUJOURS la liste neutre. Rien de ce
        # qu'un ancien fichier contient ne peut s'y ajouter.
        #

        config = {
            "sources": list(self.DEFAULT_SOURCES),
            "keywords": (
                list(self.NEUTRAL_KEYWORDS)
                + list(self.EXTRA_KEYWORDS)
            ),
            "sectors": [],
            "show_all": False,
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
                if isinstance(entry, dict)
                and entry.get("url")
            ]

        if isinstance(stored.get("show_all"), bool):

            config["show_all"] = stored["show_all"]

        if isinstance(stored.get("max_signals"), int):

            config["max_signals"] = stored["max_signals"]

        return config

    def _write(self) -> bool:

        """
        Ecrit la configuration complete. Seul point d'ecriture du
        module : il n'existe pas deux chemins qui pourraient se
        contredire.
        """

        payload = {
            "sectors": list(
                self.config.get("sectors", [])
            ),
            "keywords": list(
                self.config.get("keywords", [])
            ),
            "sources": list(
                self.config.get("sources", [])
            ),
            "show_all": bool(
                self.config.get("show_all", False)
            ),
            "max_signals": int(
                self.config.get(
                    "max_signals", self.MAX_SIGNALS
                )
            ),
        }

        saved = self.workspace.write_config(
            self.CONFIG_NAME, payload
        )

        if not saved:

            self.last_error = (
                "Ecriture impossible dans "
                f"{self.workspace.config()}"
            )

        return saved

    def persisted(self) -> Dict[str, Any]:

        """
        Relit le fichier depuis le disque et renvoie ce qu'il
        contient REELLEMENT. L'interface ne se contente pas de
        croire ce qu'elle a envoye.
        """

        return self.workspace.read_config(
            self.CONFIG_NAME,
            default={},
        ) or {}

    def neutralize(self) -> bool:

        """
        Reecrit le fichier avec la seule liste neutre. Appele au
        premier chargement : un fichier ecrit par une version
        anterieure est nettoye sans intervention de l'utilisateur.
        """

        return self._write()

    #
    # --------------------------------------------------
    # Reglages

    def set_sectors(self, keys: List[str]) -> bool:

        cleaned = [
            str(key).strip().lower()
            for key in keys or []
            if str(key).strip()
            and SectorCatalog.get(key) is not None
        ]

        self.config["sectors"] = cleaned

        return self._write()

    def set_show_all(self, value: bool) -> bool:

        self.config["show_all"] = bool(value)

        return self._write()

    def save_config(
        self,
        sources=None,
        keywords=None,
    ) -> bool:

        if isinstance(sources, list):

            self.config["sources"] = [
                entry
                for entry in sources
                if isinstance(entry, dict)
                and entry.get("url")
            ]

        if isinstance(keywords, list):

            added = [
                str(word).strip()
                for word in keywords
                if str(word).strip()
            ]

            self.config["keywords"] = (
                list(MarketWatch.NEUTRAL_KEYWORDS)
                + list(MarketWatch.EXTRA_KEYWORDS)
                + added
            )

        return self._write()

    #
    # --------------------------------------------------
    # Sources actives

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

    #
    # --------------------------------------------------
    # Lecture des articles

    @staticmethod
    def _home_url(url: str) -> str:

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

    def _matches(
        self,
        article: Dict[str, Any],
        keywords: List[str],
    ) -> List[str]:

        haystack = self._haystack(article)

        if not haystack.strip():

            return []

        return [w for w in keywords if w and w in haystack]

    def _mentions(
        self,
        article: Dict[str, Any],
        names: List[str],
    ) -> List[str]:

        haystack = self._haystack(article)

        if not haystack.strip():

            return []

        return [
            name
            for name in (names or [])
            if name
            and len(name) >= 3
            and name.lower() in haystack
        ]

    def _sector_filters(
        self,
        source: Dict[str, Any],
    ) -> List[str]:

        return [
            str(item)
            for item in (source.get("filters") or [])
            if item
        ]

    def _passes_filter(
        self,
        article: Dict[str, Any],
        filters: List[str],
    ) -> bool:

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
        show_all: bool = None,
    ) -> Dict[str, Any]:

        from concurrent.futures import (
            ThreadPoolExecutor,
        )

        keep_everything = (
            bool(show_all)
            if show_all is not None
            else bool(self.config.get("show_all", False))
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

        discarded = 0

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

                    discarded += 1

                    continue

                words = self._matches(
                    article, keywords
                )

                mentionned = self._mentions(
                    article, suppliers
                )

                related_houses = self._mentions(
                    article, houses
                )

                related_clients = self._mentions(
                    article, clients
                )

                relevant = bool(
                    words
                    or mentionned
                    or related_houses
                    or related_clients
                )

                if not keep_everything and not relevant:

                    discarded += 1

                    continue

                link = article.get("link", "")

                sector = sectors[0] if sectors else ""

                signals.append(
                    {
                        "title": article.get("title", ""),
                        "link": link,
                        "source_url": home,
                        "date": article.get("date", ""),
                        "summary": article.get(
                            "summary", ""
                        ),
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
                        "relevant": relevant,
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
            "discarded": discarded,
            "show_all": keep_everything,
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
                "Chaque signal renvoie a l'article d'origine."
            ),
        }
