"""
Catalogue des sources de veille, classees par rayon.

NEUTRE : aucune marque du portefeuille de l'utilisateur n'apparait
ici. Ce sont des medias professionnels publics, classes par rayon
de distribution.

REGLE DES FILTRES, ET C'EST LA REGLE CENTRALE :

  un filtre ne contient QUE du vocabulaire exclusif a son rayon.

  Les mots transverses sont INTERDITS : produit, rayon, marque,
  marche, distribution, prix, gms, grande distribution, magasin,
  agricole. Ils apparaissent dans presque tous les articles de la
  presse professionnelle, quel que soit le sujet. Les admettre
  faisait remonter des articles sur le colza ou les cereales dans
  le rayon liquides.

  Consequence assumee : un article qu'aucun filtre ne reconnait
  n'appartient a aucun rayon. Il est ecarte, jamais range dans
  un fourre-tout.

LANGUES : chaque source declare sa langue. Une source non
francophone est marquee traduisible, et l'interface propose la
traduction a la demande (Ollama, en local).
"""

import re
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
                    "name": "LSA Epicerie",
                    "url": LSA_URL,
                    "lang": "fr",
                    "status": "verifie",
                    "filter": (
                        "epicerie|conserves?|pates?|riz|huiles?|"
                        "condiments?|sauces?|biscuits?|chocolat|"
                        "cafe|farine|sucre|confiture|miel|"
                        "aperitif|snack|petit-dejeuner|"
                        "cereales|boulangerie|patisserie"
                    ),
                },
                {
                    "name": "Lineaires",
                    "url": "https://www.lineaires.com/rss/feed/",
                    "lang": "fr",
                    "status": "a_tester",
                    "filter": (
                        "epicerie|conserves?|pates?|riz|"
                        "huiles?|biscuits?|chocolat|cafe|"
                        "farine|sucre|aperitif"
                    ),
                },
                {
                    "name": "Reussir",
                    "url": "https://www.reussir.fr/rss.xml",
                    "lang": "fr",
                    "status": "verifie",
                    "filter": (
                        "epicerie|conserve|pates|riz|huile|"
                        "biscuit|chocolat|cafe|farine|sucre|"
                        "cereales|ble|orge|mais|"
                        "viande|fromage|legume|fruit"
                    ),
                },
                {
                    "name": "FoodNavigator",
                    "url": (
                        "https://www.foodnavigator.com"
                        "/Info/FoodNavigator-RSS"
                    ),
                    "lang": "en",
                    "status": "verifie",
                    "filter": (
                        "snack|ingredient|reformulation|"
                        "sugar|flavour|flavor|bakery|"
                        "confectionery|dairy|plant-based|"
                        "packaging|shelf-life|recipe"
                    ),
                },
                {
                    "name": "Food Business News",
                    "url": (
                        "https://www.foodbusinessnews.net"
                        "/rss/articles"
                    ),
                    "lang": "en",
                    "status": "verifie",
                    "filter": (
                        "snack|cereal|beverage|confectionery|"
                        "bakery|ingredient|flavor|flavour|"
                        "dairy|frozen|sauce|seasoning"
                    ),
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
                        "vins?|viticole|vigneron|caviste|"
                        "boissons?|spiritueux|bieres?|brasserie|"
                        "champagne|cremant|cremants|"
                        "cognac|whisky|whiskeys?|rhum|gins?|"
                        "vodka|tequila|cocktails?|"
                        "bouteilles?|millesimes?|"
                        "cepages?|sommelier|oenolog|alcools?|"
                        "energisantes?|sans alcool"
                    ),
                },
                {
                    "name": "Vitisphere",
                    "url": "https://www.vitisphere.com/rss",
                    "lang": "fr",
                    "status": "verifie",
                    "filter": (
                        "vins?|vignes?|viticole|vigneron|"
                        "viticulteur|cepages?|vendanges?|"
                        "millesimes?|oenolog|"
                        "chais?|caves?|caviste|raisin|"
                        "appellation|domaines?|negociant|"
                        "degustation|sommelier|bouteilles?|"
                        "distillation|alcool"
                    ),
                },
                {
                    "name": "Rayon Boissons",
                    "url": (
                        "https://www.rayon-boissons.com"
                        "/feed"
                    ),
                    "lang": "fr",
                    "status": "a_tester",
                    "filter": (
                        "vins?|boissons?|bieres?|spiritueux|"
                        "champagne|cremant|caviste|"
                        "bouteilles?|alcool|brasserie|"
                        "cocktails?|sans alcool|energisante"
                    ),
                },
                {
                    "name": "Reussir Vigne",
                    "url": (
                        "https://www.reussir.fr"
                        "/vigne/rss.xml"
                    ),
                    "lang": "fr",
                    "status": "verifie",
                    "filter": (
                        "vignes?|vins?|viticole|viticulteur|"
                        "vignerons?|cepages?|vendanges?|"
                        "millesimes?|oenolog|"
                        "chais?|caves?|raisin|appellation|"
                        "domaines?|bouteilles?|degustation|"
                        "sommelier|negociant|vinicole"
                    ),
                },
                {
                    "name": "The Drinks Business",
                    "url": (
                        "https://www.thedrinksbusiness.com"
                        "/rss"
                    ),
                    "lang": "en",
                    "status": "verifie",
                    "filter": (
                        "wines?|spirits?|beers?|whisk|"
                        "gins?|rums?|vodkas?|champagne|"
                        "brewer|distiller|"
                        "bottles?|vintage|cocktails?|"
                        "prosecco|tequila|liqueur|sommelier"
                    ),
                },
                {
                    "name": "The Spirits Business",
                    "url": (
                        "https://www.thespiritsbusiness.com"
                        "/feed"
                    ),
                    "lang": "en",
                    "status": "verifie",
                    "filter": (
                        "spirits?|whisk|gins?|rums?|"
                        "vodkas?|tequilas?|brandy|"
                        "cognac|liqueurs?|distiller|"
                        "bottles?|cocktails?|bartender"
                    ),
                },
                {
                    "name": "Vinetur",
                    "url": (
                        "https://www.vinetur.com"
                        "/es/latest/rss.html"
                    ),
                    "lang": "es",
                    "status": "verifie",
                    "filter": (
                        "vinos?|bodegas?|uvas?|cosecha|"
                        "denominacion|destilados?|cervezas?|"
                        "licores?|espirituosos?|champan|"
                        "cava|botellas?|vendimia|"
                        "enolog|viticultor|sumiller|"
                        "wine|winery"
                    ),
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
                        "frais|cremerie|charcuterie|"
                        "traiteur|fromages?|laitiers?|"
                        "viandes?|volailles?|legumes?|"
                        "fruits?|surgeles?|poissons?|"
                        "yaourts?|beurre|boucherie|poissonnerie|"
                        "charcutier"
                    ),
                },
                {
                    "name": "Lineaires Frais",
                    "url": "https://www.lineaires.com/rss/feed/",
                    "lang": "fr",
                    "status": "a_tester",
                    "filter": (
                        "cremerie|charcuterie|traiteur|"
                        "fromages?|laitiers?|viandes?|"
                        "legumes?|fruits?|surgeles?|frais"
                    ),
                },
                {
                    "name": "Process Alimentaire",
                    "url": (
                        "https://www.processalimentaire.com"
                        "/rss"
                    ),
                    "lang": "fr",
                    "status": "a_tester",
                    "filter": (
                        "laitiers?|viandes?|fromages?|"
                        "cremerie|charcuterie|traiteur|"
                        "surgeles?|poissons?|legumes?|"
                        "fruits?|volailles?"
                    ),
                },
                {
                    "name": "RIA",
                    "url": "https://www.ria.fr/rss",
                    "lang": "fr",
                    "status": "a_tester",
                    "filter": (
                        "laitiers?|viandes?|fromages?|"
                        "legumes?|fruits?|surgeles?|traiteur|"
                        "cremerie|charcuterie|volailles?|"
                        "poissons?|yaourts?"
                    ),
                },
                {
                    "name": "FoodNavigator Frais",
                    "url": (
                        "https://www.foodnavigator.com"
                        "/arc/outboundfeeds/rss/"
                    ),
                    "lang": "en",
                    "status": "verifie",
                    "filter": (
                        "dairy|meat|cheese|fresh|"
                        "chilled|produce|frozen|seafood|"
                        "bakery|plant-based|yogurt|"
                        "poultry|vegetables?|fruits?"
                    ),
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
                        "bazar|non-alimentaire|maison|"
                        "discount|bricolage|jardin|textile|"
                        "destockage|equipement|droguerie|"
                        "meubles?|cuisine|outillage|"
                        "literie|menage|sport|loisirs?|"
                        "electromenager|decoration"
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
                    "filter": (
                        "negoce|bricolage|materiaux|"
                        "outillage|quincaillerie"
                    ),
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
                    "filter": (
                        "commerce|commerces|magasin|"
                        "entreprise|economie|emploi|"
                        "ouverture|fermeture|producteur|"
                        "agriculteur|filiere|circuit court|"
                        "cooperative|artisan"
                    ),
                },
                {
                    "name": "Le Journal des Entreprises",
                    "url": (
                        "https://www.lejournaldesentreprises"
                        ".com/rss-france"
                    ),
                    "lang": "fr",
                    "status": "verifie",
                    "filter": (
                        "commerce|commerces|agroalimentaire|"
                        "entreprise|economie|"
                        "croissance|rachat|investissement|"
                        "magasin|franchise|"
                        "producteur|artisan"
                    ),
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
    def filters_for(
        cls,
        keys: List[str],
    ) -> Dict[str, str]:

        filters: Dict[str, str] = {}

        for key in keys or []:

            sector = cls.get(key)

            if sector is None:

                continue

            expressions = [
                source["filter"]
                for source in sector["sources"]
                if source.get("filter")
            ]

            if not expressions:

                continue

            filters[key] = "|".join(expressions)

        return filters

    @classmethod
    def resolve(
        cls,
        article: Dict[str, Any],
        declared: List[str],
    ) -> List[str]:

        """
        Rayons auxquels un article appartient.

        Un article qu'aucun filtre ne reconnait n'appartient a
        aucun rayon : il est ecarte.
        """

        text = (
            f"{article.get('title', '')} "
            f"{article.get('summary', '')} "
            f"{article.get('category', '')}"
        )

        filters = cls.filters_for(declared)

        if not filters:

            return list(declared)

        return [
            key
            for key, expression in filters.items()
            if cls._matches_filter(text, expression)
        ]

    @classmethod
    def sources_for(
        cls,
        keys: List[str],
    ) -> List[Dict[str, Any]]:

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
                    }

                    grouped[url] = entry

                    continue

                if key not in entry["sectors"]:

                    entry["sectors"].append(key)

        return list(grouped.values())

    @classmethod
    def catalog(cls) -> List[Dict[str, Any]]:

        return [
            {
                "key": key,
                "label": sector["label"],
                "description": sector["description"],
                "source_count": len(sector["sources"]),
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
                    for source in sector["sources"]
                ],
            }
            for key, sector in cls.SECTORS.items()
        ]
