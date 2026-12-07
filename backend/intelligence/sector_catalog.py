"""
Catalogue des sources de veille, classees par rayon.

NEUTRE : aucune marque du portefeuille de l'utilisateur n'apparait
ici. Ce sont des medias professionnels publics, classes par rayon
de distribution. L'utilisateur choisit ses rayons, NOVA pioche
dans ce catalogue.

SOURCES FRANCAISES ET ANGLOPHONES : les medias francais couvrent
la distribution et la reglementation, les medias anglophones
couvrent l'innovation produit et les tendances mondiales. Les deux
sont necessaires : attendre qu'une innovation arrive en France est
trop tard pour un chef de rayon.

UNE SOURCE PEUT SERVIR PLUSIEURS RAYONS. LSA couvre toute la
distribution : il est present en epicerie, en liquides, en frais et
en bazar. Le champ "filter" restreint alors les articles retenus a
ceux dont le texte correspond au rayon concerne. La lecture du flux
reste unique : le filtre s'applique apres.

ETAT DES SOURCES : "verifie" quand un outil de lecture de flux a
confirme le fonctionnement, "a_tester" sinon. NOVA signale les
sources en echec dans sources_failed, l'utilisateur sait donc
toujours ce qui a repondu et ce qui n'a pas repondu.
"""

from typing import Any
from typing import Dict
from typing import List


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
    def sources_for(
        cls,
        keys: List[str],
    ) -> List[Dict[str, Any]]:

        """
        Sources des rayons demandes, sans doublon d'URL. Une meme
        source peut servir plusieurs rayons : elle n'est lue qu'une
        fois, mais chaque rayon garde son propre filtre.

        Les entrees sont donc regroupees par URL, avec la liste des
        couples (rayon, filtre) a appliquer.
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
    def keywords_for(
        cls,
        keys: List[str],
    ) -> List[str]:

        """
        Mots-cles neutres de filtrage. Generiques : aucun nom de
        marque, aucune categorie propre a une activite.
        """

        return [
            "lancement",
            "nouveaute",
            "innovation",
            "referencement",
            "promotion",
            "prix",
            "hausse",
            "recul",
            "tendance",
            "rupture",
        ]

    @classmethod
    def catalog(cls) -> List[Dict[str, Any]]:

        """
        Catalogue complet, tel que l'interface l'affiche : chaque
        rayon avec son libelle, sa description et ses sources.
        """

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
