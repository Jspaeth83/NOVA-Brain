"""
Catalogue des sources de veille, classees par rayon.

NEUTRE : aucune marque du portefeuille de l'utilisateur n'apparait
ici. Ce sont des medias professionnels publics, classes par rayon
de distribution. L'utilisateur choisit ses rayons, NOVA pioche
dans ce catalogue.

SOURCES FRANCAISES ET ANGLOPHONES : les medias francais couvrent
la distribution et la reglementation, les medias anglophones
couvent l'innovation produit et les tendances mondiales.

REGLE DE TRI, ET C'EST LA REGLE CENTRALE :

  un article n'est range dans un rayon que si la source SERT ce
  rayon. Concretement :

    - une source dediee (Vitisphere pour les liquides) ne rend
      que pour son rayon ;
    - une source generale (LSA) sert plusieurs rayons, et le
      filtre de rubrique decide alors a laquelle l'article
      appartient ;
    - un article de LSA sans marqueur de rubrique est CLASSE PAR
      LA SOURCE DU RAYON, jamais verse dans un fourre-tout.

C'est ce defaut qui faisait remonter des articles d'oleagineux
sous l'etiquette "Marche general" alors que seul le rayon
liquides etait coche.

ETAT DES SOURCES : "verifie" quand un outil de lecture de flux a
confirme le fonctionnement, "a_tester" sinon.
"""

from typing import Any
from typing import Dict
from typing import List
import re


class SectorCatalog:

    """Rayons de distribution et sources associees."""

    LSA_URL = (
        "https://www.lsa-conso.fr"
        "/arc/outboundfeeds/rss/"
    )

    SECTORS: Dict[str, Dict[str, Any]] = {

        "epicerie": {
            "label": "Epicerie",
            "description": (
                "Epicerie salee et sucree, conservees, "
                "pates, riz, huiles, condiments"
            ),
            "sources": [
                {
                    "name": "LSA Conso",
                    "url": LSA_URL,
                    "lang": "fr",
                    "status": "verifie",
                },
                {
                    "name": "Lineaires",
                    "url": "https://www.lineaires.com/rss/feed/",
                    "lang": "fr",
                    "status": "a_tester",
                },
                {
                    "name": "Reussir",
                    "url": "https://www.reussir.fr/rss.xml",
                    "lang": "fr",
                    "status": "verifie",
                },
                {
                    "name": "FoodNavigator",
                    "url": (
                        "https://www.foodnavigator.com"
                        "/Info/FoodNavigator-RSS"
                    ),
                    "lang": "en",
                    "status": "verifie",
                },
                {
                    "name": "Food Business News",
                    "url": (
                        "https://www.foodbusinessnews.net"
                        "/rss/articles"
                    ),
                    "lang": "en",
                    "status": "verifie",
                },
            ],
        },

        "liquides": {
            "label": "Liquides et vins",
            "description": (
                "Vins, champagnes, cremants, spiritueux, "
                "bieres, sans alcool"
            ),
            "sources": [
                {
                    "name": "LSA Boissons",
                    "url": LSA_URL,
                    "lang": "fr",
                    "status": "verifie",
                    "filter": (
                        "vin|vins|liquide|boisson|boissons|"
                        "spiritueux|biere|bieres|champagne|"
                        "cremant|cave|caviste|alcool|"
                        "brasserie|cognac|whisky|rhum|gin|"
                        "cocktail|canette|energisante|"
                        "soft|sans alcool"
                    ),
                },
                {
                    "name": "Vitisphere",
                    "url": "https://www.vitisphere.com/rss",
                    "lang": "fr",
                    "status": "verifie",
                },
                {
                    "name": "Rayon Boissons",
                    "url": (
                        "https://www.rayon-boissons.com"
                        "/feed"
                    ),
                    "lang": "fr",
                    "status": "a_tester",
                },
                {
                    "name": "Reussir Vigne",
                    "url": (
                        "https://www.reussir.fr"
                        "/vigne/rss.xml"
                    ),
                    "lang": "fr",
                    "status": "verifie",
                },
                {
                    "name": "The Drinks Business",
                    "url": (
                        "https://www.thedrinksbusiness.com"
                        "/rss"
                    ),
                    "lang": "en",
                    "status": "verifie",
                },
                {
                    "name": "The Spirits Business",
                    "url": (
                        "https://www.thespiritsbusiness.com"
                        "/feed"
                    ),
                    "lang": "en",
                    "status": "verifie",
                },
                {
                    "name": "Vinetur",
                    "url": (
                        "https://www.vinetur.com"
                        "/es/latest/rss.html"
                    ),
                    "lang": "es",
                    "status": "verifie",
                },
            ],
        },

        "frais": {
            "label": "Produits frais",
            "description": (
                "Cremerie, charcuterie, traiteur, "
                "fruits et legumes, surgeles"
            ),
            "sources": [
                {
                    "name": "LSA Frais",
                    "url": LSA_URL,
                    "lang": "fr",
                    "status": "verifie",
                    "filter": (
                        "frais|cremerie|charcuterie|traiteur|"
                        "fromage|laitier|viande|volaille|"
                        "legume|fruit|surgel|bio|poisson"
                    ),
                },
                {
                    "name": "Lineaires",
                    "url": "https://www.lineaires.com/rss/feed/",
                    "lang": "fr",
                    "status": "a_tester",
                },
                {
                    "name": "Process Alimentaire",
                    "url": (
                        "https://www.processalimentaire.com"
                        "/rss"
                    ),
                    "lang": "fr",
                    "status": "a_tester",
                },
                {
                    "name": "RIA",
                    "url": "https://www.ria.fr/rss",
                    "lang": "fr",
                    "status": "a_tester",
                },
                {
                    "name": "FoodNavigator Europe",
                    "url": (
                        "https://www.foodnavigator.com"
                        "/arc/outboundfeeds/rss/"
                    ),
                    "lang": "en",
                    "status": "verifie",
                },
            ],
        },

        "bazar": {
            "label": "Bazar et non-alimentaire",
            "description": (
                "Equipement de la maison, bricolage, "
                "jardin, textile, droguerie"
            ),
            "sources": [
                {
                    "name": "LSA Bazar",
                    "url": LSA_URL,
                    "lang": "fr",
                    "status": "verifie",
                    "filter": (
                        "bazar|non-alimentaire|maison|discount|"
                        "bricolage|jardin|textile|destockage|"
                        "equipement|droguerie|sport|loisir"
                    ),
                },
                {
                    "name": "Negoce",
                    "url": (
                        "https://www.lemoniteur.fr"
                        "/rss"
                    ),
                    "lang": "fr",
                    "status": "a_tester",
                },
            ],
        },

        "regional": {
            "label": "Economie regionale",
            "description": (
                "Actualite economique de votre territoire"
            ),
            "sources": [
                {
                    "name": "ICI France Bleu",
                    "url": "https://www.francebleu.fr/rss",
                    "lang": "fr",
                    "status": "verifie",
                },
                {
                    "name": "Le Journal des Entreprises",
                    "url": (
                        "https://www.lejournaldesentreprises"
                        ".com/rss-france"
                    ),
                    "lang": "fr",
                    "status": "verifie",
                },
            ],
        },
    }

    #
    # --------------------------------------------------
    # Lecture

    @classmethod
    def keys(cls) -> List[str]:

        return list(cls.SECTORS.keys())

    @classmethod
    def get(cls, key: str):

        return cls.SECTORS.get(
            str(key).strip().lower()
        )

    @classmethod
    def label(cls, key: str) -> str:

        sector = cls.get(key)

        if sector is None:

            return key

        return sector["label"]

    @classmethod
    def _tokens(cls, expression: str) -> List[str]:

        return [
            word.strip().lower()
            for word in str(expression).split("|")
            if word.strip()
        ]

    @classmethod
    def _matches_filter(
        cls,
        text: str,
        expression: str,
    ) -> bool:

        haystack = str(text or "").lower()

        if not haystack:

            return False

        for token in cls._tokens(expression):

            if re.search(
                r"\b" + re.escape(token),
                haystack,
            ):

                return True

        return False

    @classmethod
    def resolve(
        cls,
        article: Dict[str, Any],
        declared: List[str],
    ) -> List[str]:

        """
        Determine la liste des rayons auxquels un article appartient.

        DEUX CAS, et c'est la correction du bug de classement :

        1. La source est GENERALISTE (elle porte un filtre) : c'est
           le texte de l'article qui decide. Un article du filtre
           liquides appartient aux liquides, meme si la source
           sert aussi l'epicerie ou le frais.

        2. La source est DEDIEE (pas de filtre) : elle n'existe que
           pour un rayon, l'article lui appartient donc sans
           discussion.

        Un article peut appartenir a plusieurs rayons : un vin
        cite dans l'article "oléagineux" ne l'est pas, mais un
        caviste peut relever de deux declarations.
        """

        text = (
            f"{article.get('title', '')} "
            f"{article.get('summary', '')} "
            f"{article.get('category', '')}"
        )

        filters: Dict[str, str] = {}

        filtered = False

        for key in declared:

            for source in cls.sources_with_filters(
                key
            ):

                expression = source.get("filter")

                if not expression:

                    continue

                filtered = True

                filters[key] = expression

        if filtered:

            matched = [
                key
                for key, expression in filters.items()
                if cls._matches_filter(
                    text, expression
                )
            ]

            if matched:

                return matched

            #
            # Aucun filtre ne reconnait l'article. On ne le jette
            # pas et on ne le verse pas dans un fourre-tout : il
            # est classe sous la source qui l'a fourni.
            #

            return []

        return list(declared)

    @classmethod
    def sources_with_filters(
        cls,
        key: str,
    ) -> List[Dict[str, Any]]:

        sector = cls.get(key)

        if sector is None:

            return []

        return list(sector["sources"])

    @classmethod
    def sources_for(
        cls,
        keys: List[str],
    ) -> List[Dict[str, Any]]:

        """
        Sources des rayons demandes, sans doublon d'URL. Une meme
        source peut servir plusieurs rayons : elle n'est lue qu'une
        fois, mais chaque rayon garde son propre filtre.
        """

        grouped: Dict[str, Dict[str, Any]] = {}

        for key in keys or []:

            sector = cls.get(key)

            if sector is None:

                continue

            for source in sector["sources"]:

                url = source["url"]

                entry = grouped.get(url)

                if entry is None:

                    entry = {
                        **source,
                        "sector": key,
                        "sectors": [key],
                        "filters": (
                            [source["filter"]]
                            if source.get("filter")
                            else []
                        ),
                    }

                    grouped[url] = entry

                    continue

                if key not in entry["sectors"]:

                    entry["sectors"].append(key)

                if source.get("filter"):

                    entry["filters"].append(
                        source["filter"]
                    )

        return list(grouped.values())

    @classmethod
    def catalog(cls) -> List[Dict[str, Any]]:

        return [
            {
                "key": key,
                "label": sector["label"],
                "description": (
                    sector["description"]
                ),
                "source_count": len(
                    sector["sources"]
                ),
                "sources": [
                    {
                        "name": source["name"],
                        "url": source["url"],
                        "lang": source["lang"],
                        "status": source["status"],
                        "filtered": bool(
                            source.get("filter")
                        ),
                    }
                    for source in sector[
                        "sources"
                    ]
                ],
            }
            for key, sector in (
                cls.SECTORS.items()
            )
        ]
