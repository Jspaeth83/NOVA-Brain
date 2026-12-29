"""
Veille metier : signaux de marche croises avec les donnees NOVA.

CLASSEMENT PAR RAYON :

  un article est range dans un rayon si son TEXTE touche le
  vocabulaire de ce rayon (SectorCatalog.resolve). Un article
  qu'aucun filtre ne reconnait n'appartient a aucun rayon : il
  est ecarte en mode "ce qui me concerne", et simplement etiquete
  en mode "tout ce qui parait".

  Chaque signal porte le rayon sous lequel il a ete retenu
  ("sector_label"), pour que l'interface le range au bon endroit.

ETIQUETTES TRANSVERSES :

  a cote de son rayon, chaque signal porte les etiquettes
  trouvees par SectorCatalog.tags_for : "grande_distribution"
  et "innovation". Elles ne classent pas l'article : elles
  permettent de filtrer plus finement, quel que soit le rayon.

TRAcABILITE : lien de l'article, page du media, langue.
TRADUCTION : toute source non francophone est marquee
  traduisible, et l'interface propose la traduction a la demande.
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
            "status": "restreint",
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

        return self.workspace.read_config(
            self.CONFIG_NAME,
            default={},
        ) or {}

    def neutralize(self) -> bool:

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

            self.config["keywords"] = (
                list(MarketWatch.NEUTRAL_KEYWORDS)
                + list(MarketWatch.EXTRA_KEYWORDS)
                + [
                    str(word).strip()
                    for word in keywords
                    if str(word).strip()
                ]
            )

        return self._write()

    #
    # --------------------------------------------------
    # Sources actives

    def active_sources(self) -> List[Dict[str, Any]]:

        sectors = self.config.get("sectors") or []

        if sectors:
            sources = SectorCatalog.sources_for(sectors)
        else:
            sources = list(
                self.config.get("sources")
                or self.DEFAULT_SOURCES
            )
        restricted_urls = {
            source["url"]
            for sector_key in SectorCatalog.keys()
            for source in SectorCatalog.get(sector_key)["sources"]
            if source.get("status") == "restreint"
        }
        return [
            source for source in sources
            if source.get("status") != "restreint"
            and source.get("url") not in restricted_urls
        ]

    #
    # --------------------------------------------------
    # Outils

    @staticmethod
    def _home_url(url: str) -> str:

        import re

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

        declared = list(
            self.config.get("sectors") or []
        )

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

        by_tag: Dict[str, int] = {}

        discarded = 0

        for source in sources:

            name = source.get("name", source["url"])

            articles = results.get(name)

            if not articles:

                failed.append(name)

                continue

            tested.append(name)

            home = self._home_url(source["url"])

            lang = source.get("lang", self.FRENCH)

            for article in articles[: self.MAX_PER_SOURCE]:

                matched = SectorCatalog.resolve(
                    article, declared
                )

                if not matched and not keep_everything:

                    discarded += 1

                    continue

                tags = SectorCatalog.tags_for(
                    article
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

                sectors = matched or [
                    source.get("sector", "")
                ]

                sector = sectors[0] if sectors else ""

                link = article.get("link", "")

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
                        "tags": tags,
                        "innovation": (
                            "innovation" in tags
                        ),
                        "grande_distribution": (
                            "grande_distribution" in tags
                        ),
                        "lang": lang,
                        "translatable": (
                            lang != self.FRENCH
                        ),
                        "has_link": bool(link),
                        "suppliers": mentionned,
                        "houses": related_houses,
                        "clients": related_clients,
                        "relevant": bool(
                            mentionned
                            or related_houses
                            or related_clients
                        ),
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

                for tag in tags:

                    by_tag[tag] = (
                        by_tag.get(tag, 0) + 1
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
            "sectors": declared,
            "by_sector": by_sector,
            "by_tag": by_tag,
            "available_tags": list(
                SectorCatalog.TAGS.keys()
            ),
            "note": (
                "Veille sur flux RSS publics, sans cle API. "
                "Chaque signal renvoie a l'article d'origine."
            ),
        }
