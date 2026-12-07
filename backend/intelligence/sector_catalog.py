"""
Catalogue des sources de veille, classees par rayon.

NEUTRE : aucune marque du portefeuille de l'utilisateur n'apparait
ici. Ce sont des medias professionnels publics, classes par rayon
de distribution.

REGLE DES FILTRES, ET C'EST LA REGLE CENTRALE :

  un filtre de rayon ne contient QUE du vocabulaire exclusif a ce
  rayon. Les mots transverses sont INTERDITS comme critere de
  classement : produit, rayon, marche, prix, distribution. Ils
  apparaissent dans presque tous les articles de la presse
  professionnelle et feraient tomber n'importe quoi dans n'importe
  quel rayon.

  Consequence assumee : un article qu'aucun filtre ne reconnait
  n'appartient a aucun rayon. Il est ecarte en mode "ce qui me
  concerne", jamais range dans un fourre-tout.

ETIQUETTES TRANSVERSES :

  a cote de son rayon, un article peut porter deux etiquettes
  independantes, qui ne le classent pas mais permettent de filtrer
  plus finement :

    - grande_distribution : l'article parle d'enseignes, de
      centrales d'achat, de referencement, de GMS ;
    - innovation : lancement, nouvelle reference, reformulation,
      tendance de fond.

  Une innovation chez une enseigne portera donc les deux.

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

    #
    # Etiquettes transverses : elles ne classent pas l'article dans
    # un rayon, elles s'y ajoutent.
    #

    TAGS: Dict[str, str] = {
        "grande_distribution": (
            "carrefour|leclerc|intermarche|auchan|casino|"
            "systeme u|super u|hyper u|provera|"
            "cora|monoprix|franprix|colruyt|"
            "lidl|aldi|netto|norma|action|"
            "centrale d'achat|centrale|enseigne|"
            "gms|gsa|hypermarche|supermarche|"
            "referencement|sourcing|"
            "marque propre|mdp|marque de distributeur|"
            "magasin|point de vente|promotion|"
            "catalogue|prospectus|prix|caisse|"
            "galec|itm|distribue|"
            "grande distribution|distribution alimentaire|"
            "inflation|panier moyen|frequentation"
        ),
        "innovation": (
            "lancement|lancer|lance|nouveaute|nouvelle|"
            "nouveau|inedit|innovation|innove|"
            "reformulation|nouvelle recette|"
            "packaging|emballage|format|"
            "tendance|tendances|marche porteur|"
            "start-up|startup|scale-up|"
            "vegan|vegetal|vegetale|bio|sans sucre|"
            "sans alcool|no-low|alternatif|"
            "exclusivite|premiere|concept|"
            "laboratoire|recherche|developpement|"
            "partenariat|acquisition|rachat|"
            "innovation produit|nouvelle reference"
        ),
    }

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

        "dph": {
            "label": "DPH",
            "description": (
                "Droguerie, parfumerie, hygiene : "
                "soins, beaute, entretien, bebe"
            ),
            "sources": [
                {
                    "name": "LSA DPH",
                    "url": LSA_URL,
                    "lang": "fr",
                    "status": "verifie",
                    "filter": (
                        "dph|droguerie|parfumerie|hygiene|"
                        "cosmetiques?|beaute|"
                        "soins?|shampooing|gel douche|"
                        "dentifrice|deodorant|rasage|"
                        "maquillage|parfums?|creme|"
                        "lessive|adoucissant|entretien|"
                        "menage|nettoyant|vaisselle|"
                        "couches|bebe|puericulture|"
                        "pharmacie|parapharmacie|"
                        "complement alimentaire|proteine"
                    ),
                },
                {
                    "name": "Lineaires DPH",
                    "url": "https://www.lineaires.com/rss/feed/",
                    "lang": "fr",
                    "status": "a_tester",
                    "filter": (
                        "dph|droguerie|parfumerie|hygiene|"
                        "cosmetique|beaute|soins|entretien|"
                        "lessive|menage|bebe|puericulture"
                    ),
                },
                {
                    "name": "LSA Beaute",
                    "url": LSA_URL,
                    "lang": "fr",
                    "status": "verifie",
                    "filter": (
                        "beaute|cosmetique|soin|"
                        "parfum|maquillage|hygiene|"
                        "dermato|cheveux|peau"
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
                        "destockage|equipement|"
                        "meubles?|cuisine|outillage|"
                        "literie|sport|loisirs?|"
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
    def tags_for(
        cls,
        article: Dict[str, Any],
    ) -> List[str]:

        """
        Etiquettes transverses de l'article. Elles ne le classent
        pas dans un rayon : elles s'y ajoutent.
        """

        text = (
            f"{article.get('title', '')} "
            f"{article.get('summary', '')} "
            f"{article.get('category', '')}"
        )

        return [
            name
            for name, expression in cls.TAGS.items()
            if cls._matches_filter(text, expression)
        ]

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
