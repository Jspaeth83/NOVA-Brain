"""
Catalogue des sources de veille, classees par rayon.

NEUTRE : aucune marque du portefeuille de l'utilisateur n'apparait
ici. Ce sont des medias professionnels publics, classes par rayon
de distribution.

REGLE DE TRI :

  TOUTE source porte un filtre de rubrique, y compris les plus
  specialisees. Un media viticole publie aussi des sujets
  agricoles larges (cereales, oleagineux, fongicides) : sans
  filtre, ces articles tombaient dans le rayon liquides. Un
  article n'appartient donc a un rayon que si son texte touche
  le vocabulaire de ce rayon.

  Un article qu'aucun filtre ne reconnait n'est range nulle part
  en mode "ce qui me concerne". Il n'existe pas de fourre-tout.

ETAT DES SOURCES : "verifie" quand un outil de lecture de flux a
confirme le fonctionnement, "a_tester" sinon.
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
                    "name": "LSA Conso",
                    "url": LSA_URL,
                    "lang": "fr",
                    "status": "verifie",
                    "filter": (
                        "epicerie|conserve|conservees|pate|pates|"
                        "riz|huile|huiles|condiment|sauce|"
                        "biscuit|chocolat|cafe|the|ceréale|ceréales|"
                        "farine|sucre|petit-dejeuner|epicerie|"
                        "rayon|marque|mdp|produit|gms|grande distribution"
                    ),
                },
                {
                    "name": "Lineaires",
                    "url": "https://www.lineaires.com/rss/feed/",
                    "lang": "fr",
                    "status": "a_tester",
                    "filter": (
                        "epicerie|frais|rayon|produit|"
                        "marque|lancement|referencement|"
                        "gms|grande distribution|magasin"
                    ),
                },
                {
                    "name": "Reussir",
                    "url": "https://www.reussir.fr/rss.xml",
                    "lang": "fr",
                    "status": "verifie",
                    "filter": (
                        "epicerie|alimentaire|consommation|"
                        "prix|marche|filiere|produit|rayon|"
                        "distribution|gms|magasin"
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
                        "snack|grocery|ingredient|retail|"
                        "launch|brand|packaging|food|"
                        "shelf|supermarket|product|"
                        "convenience|flavour|sugar|reformulation"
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
                        "retail|grocery|snack|brand|"
                        "launch|category|sales|ingredient|"
                        "consumer|product|packaging"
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
                        "vin|vins|liquide|boisson|boissons|"
                        "spiritueux|biere|bieres|champagne|"
                        "cremant|caviste|alcool|brasserie|"
                        "cognac|whisky|rhum|gin|cocktail|"
                        "canette|energisante|soft|sans alcool|"
                        "bouteille|millésime|millesime|cepage|"
                        "viticole|vigneron|sommelier|caviste"
                    ),
                },
                {
                    "name": "Vitisphere",
                    "url": "https://www.vitisphere.com/rss",
                    "lang": "fr",
                    "status": "verifie",
                    "filter": (
                        "vin|vins|vigne|viticole|vigneron|"
                        "cepage|vendange|millésime|millesime|"
                        "oenolog|chai|cave|caviste|bouteille|"
                        "agricole|raisin|alcool|distillation|"
                        "domaine|appellation|negociant"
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
                        "vin|boisson|biere|spiritueux|"
                        "rayon|marque|lancement|prix|"
                        "gms|grande distribution|promotion|"
                        "bouteille|cave|alcool"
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
                        "vigne|vin|viticole|viticulteur|"
                        "vigneron|cepage|vendange|millésime|"
                        "millesime|oenolog|chai|cave|"
                        "raisin|appellation|domaine|bouteille|"
                        "degustation|sommelier|negociant"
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
                        "wine|spirit|beer|drink|"
                        "whisky|whiskey|gin|rum|vodka|"
                        "champagne|brewery|distiller|"
                        "retail|brand|launch|market|"
                        "bottle|vintage|cocktail"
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
                        "spirit|whisky|whiskey|gin|rum|"
                        "vodka|tequila|brandy|cognac|"
                        "liqueur|distiller|bottle|brand|"
                        "market|launch|cocktail|bar"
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
                        "vino|vinos|bodega|uva|"
                        "cosecha|denominacion|destilado|"
                        "cerveza|licor|espirituoso|"
                        "champan|cava|botella|vendimia"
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
                        "frais|cremerie|charcuterie|traiteur|"
                        "fromage|laitier|viande|volaille|"
                        "legume|fruit|surgel|bio|poisson|"
                        "yaourt|beurre|boucherie|poissonnerie"
                    ),
                },
                {
                    "name": "Lineaires",
                    "url": "https://www.lineaires.com/rss/feed/",
                    "lang": "fr",
                    "status": "a_tester",
                    "filter": (
                        "frais|cremerie|charcuterie|"
                        "fromage|laitier|viande|"
                        "legume|fruit|surgel|rayon"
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
                        "frais|laitier|viande|fromage|"
                        "legume|fruit|surgel|agroalimentaire|"
                        "usine|production|qualite"
                    ),
                },
                {
                    "name": "RIA",
                    "url": "https://www.ria.fr/rss",
                    "lang": "fr",
                    "status": "a_tester",
                    "filter": (
                        "laitier|viande|fromage|"
                        "legume|fruit|surgel|traiteur|"
                        "cremerie|charcuterie|produit frais"
                    ),
                },
                {
                    "name": "FoodNavigator Europe",
                    "url": (
                        "https://www.foodnavigator.com"
                        "/arc/outboundfeeds/rss/"
                    ),
                    "lang": "en",
                    "status": "verifie",
                    "filter": (
                        "dairy|meat|cheese|fresh|"
                        "chilled|produce|frozen|seafood|"
                        "bakery|plant-based|ingredient|retail"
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
                        "bazar|non-alimentaire|maison|discount|"
                        "bricolage|jardin|textile|destockage|"
                        "equipement|droguerie|sport|loisir|"
                        "meuble|cuisine|jardin|outillage"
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
                        "negoce|distributeur|magasin|"
                        "bricolage|materiaux|outillage|"
                        "point de vente|reseau"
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
                        "commerce|magasin|entreprise|"
                        "economie|emploi|distribution|"
                        "marche|prix|ouverture|fermeture|"
                        "producteur|agriculteur|filiere"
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
                        "commerce|distribution|agroalimentaire|"
                        "entreprise|economie|marche|"
                        "croissance|rachat|investissement|"
                        "magasin|reseau|franchise"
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

        """
        Filtres de rubrique des rayons demandes. Une source peut
        servir plusieurs rayons : chacun garde sa propre expression.
        """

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

            filters[key] = "|".join(
                expressions
            )

        return filters

    @classmethod
    def resolve(
        cls,
        article: Dict[str, Any],
        declared: List[str],
    ) -> List[str]:

        """
        Rayons auxquels un article appartient.

        TOUTE source est filtree, meme la plus specialisee : un
        media viticole publie aussi des sujets sur les cereales.

        Un article qu'aucun filtre ne reconnait n'appartient a
        aucun rayon : il est ecarte, jamais range dans un
        fourre-tout.
        """

        text = (
            f"{article.get('title', '')} "
            f"{article.get('summary', '')} "
            f"{article.get('category', '')}"
        )

        filters = cls.filters_for(declared)

        if not filters:

            return list(declared)

        matched = [
            key
            for key, expression in filters.items()
            if cls._matches_filter(text, expression)
        ]

        return matched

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
