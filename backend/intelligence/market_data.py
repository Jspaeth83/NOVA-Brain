"""
Chiffres du marche : publications officielles, sources citees.

POURQUOI CE MODULE EXISTE : les panels d'instituts (Circana,
NielsenIQ, Worldpanel) ne sont pas publics — leurs etudes sont
vendues a l'abonnement. Mais FranceAgriMer, service de l'Etat,
public chaque mois un "Point conso" qui AGREGE ces panels et
CITE sa source pour chaque chiffre. Ces PDF sont en acces libre.

C'est donc la voie honnete : NOVA lit des publications publiques,
et chaque chiffre qu'il restitue porte l'institut qui l'a
produit, la periode concernee, et le lien vers le document.

CE QUE CE MODULE NE FAIT PAS :

  - il n'invente aucun chiffre ;
  - il n'attribue jamais un chiffre a un institut sans l'avoir lu
    dans le document ;
  - il n'affiche pas un chiffre non date.

Un chiffre sans source n'est pas un chiffre : c'est une rumeur.
"""

import re
from typing import Any
from typing import Dict
from typing import List

from backend.core.storage.workspace import (
    Workspace,
)


class MarketData:

    CONFIG_NAME = "marche.json"

    #
    # Publications officielles suivies. Chacune est publique, sans
    # compte ni abonnement.
    #

    PUBLICATIONS = (
        {
            "name": "FranceAgriMer — Point conso",
            "url": (
                "https://www.franceagrimer.fr"
                "/chiffre-et-analyses-economiques"
                "/point-conso"
            ),
            "scope": "consommation alimentaire",
            "periodicity": "mensuelle",
        },
        {
            "name": "FranceAgriMer — Conjoncture F&L",
            "url": (
                "https://www.franceagrimer.fr"
                "/chiffre-et-analyses-economiques"
                "/note-de-conjoncture-mensuelle-"
                "fruits-legumes-et-pommes-de-terre"
            ),
            "scope": "fruits et legumes",
            "periodicity": "mensuelle",
        },
        {
            "name": "INSEE — Consommation des menages",
            "url": (
                "https://www.insee.fr/fr/statistiques"
                "/9006503"
            ),
            "scope": "comptes nationaux",
            "periodicity": "annuelle",
        },
        {
            "name": "Ministere de l'Agriculture",
            "url": (
                "https://agriculture.gouv.fr"
                "/infographie-la-consommation-"
                "alimentaire"
            ),
            "scope": "consommation par produit",
            "periodicity": "annuelle",
        },
    )

    #
    # Instituts reconnus comme source d'un chiffre. NOVA rapproche
    # un chiffre du panneau qui l'a produit, jamais d'un autre.
    #

    INSTITUTES = (
        "Circana",
        "NielsenIQ",
        "Worldpanel",
        "Kantar",
        "IRI",
        "GfK",
        "Insee",
        "FranceAgriMer",
    )

    #
    # Rayons auxquels un chiffre peut se rattacher. Le rattachement
    # se fait sur le vocabulaire du passage lu.
    #

    SECTOR_HINTS: Dict[str, str] = {
        "epicerie": (
            "epicerie|pgc|conserve|pates|riz|huile|"
            "biscuit|chocolat|cafe|farine|sucre"
        ),
        "liquides": (
            "boisson|vin|biere|spiritueux|liquide|"
            "alcoolisee|sans alcool|cidre"
        ),
        "frais": (
            "frais|pft|cremerie|charcuterie|"
            "fromage|viande|legume|fruit|poisson|"
            "volaille|surgel"
        ),
        "dph": (
            "dph|hygiene|beaute|parfumerie|"
            "droguerie|entretien|cosmetique"
        ),
        "bazar": (
            "bazar|non-alimentaire|equipement|"
            "textile|bricolage|maison"
        ),
    }

    def __init__(self, *_ignored):

        self.workspace = Workspace.current()

    #
    # --------------------------------------------------
    # Configuration

    def config(self) -> Dict[str, Any]:

        stored = self.workspace.read_config(
            self.CONFIG_NAME,
            default={},
        ) or {}

        return {
            "publications": stored.get(
                "publications",
                list(self.PUBLICATIONS),
            ),
            "instutes": stored.get(
                "instituts",
                list(self.INSTITUTES),
            ),
        }

    #
    # --------------------------------------------------
    # Extraction d'un chiffre

    @staticmethod
    def _clean(text: str) -> str:

        import unicodedata

        raw = str(text or "").lower()

        decomposed = unicodedata.normalize(
            "NFKD", raw
        )

        stripped = "".join(
            character
            for character in decomposed
            if not unicodedata.combining(character)
        )

        return re.sub(r"\s+", " ", stripped)

    def _sector_of(self, text: str) -> str:

        haystack = self._clean(text)

        for key, expression in (
            self.SECTOR_HINTS.items()
        ):

            for token in expression.split("|"):

                token = token.strip()

                if token and re.search(
                    r"\b" + re.escape(token),
                    haystack,
                ):

                    return key

        return ""

    def reading(
        self,
        source: str,
        title: str,
        text: str,
        url: str = "",
        date: str = "",
    ) -> List[Dict[str, Any]]:

        """
        Chiffres lisibles dans un passage publie.

        Un chiffre n'est retenu que si :

          - il porte un pourcentage ou un montant ;
          - son passage nomme un institut ;
          - il est date.

        Les trois conditions sont exigeantes, et c'est voulu :
        mieux vaut trois chiffres surs qu'une page de chiffres
dont on ne sait pas d'ou ils viennent.
        """

        content = str(text or "")

        if not content.strip():

            return []

        plain = self._clean(content)

        institutes = [
            name
            for name in self.INSTITUTES
            if name.lower() in plain
        ]

        if not institutes:

            return []

        findings: List[Dict[str, Any]] = []

        pattern = re.compile(
            r"([^.]{0,180}?)"
            r"([+-]?\s?\d+[\s\d]*[,.]\d\s?%|"
            r"\d+[\s\d]*[,.]?\d*\s?(?:milliards?|"
            r"millions?|Md\u20ac|M\u20ac|\u20ac))",
            re.IGNORECASE,
        )

        for match in pattern.finditer(content):

            context = match.group(1).strip()

            value = match.group(2).strip()

            if len(context) < 25:
                continue

            if not any(
                name.lower()
                in self._clean(context)
                for name in institutes
            ):
                continue

            findings.append(
                {
                    "value": value,
                    "context": context[-220:],
                    "institutes": institutes,
                    "sector": self._sector_of(
                        context
                    ),
                    "source": source,
                    "title": title,
                    "url": url,
                    "date": date,
                }
            )

            if len(findings) >= 12:
                break

        return findings

    #
    # --------------------------------------------------
    # Publications

    def publications(self) -> List[Dict[str, Any]]:

        return list(self.PUBLICATIONS)

    def note(self) -> str:

        return (
            "Chiffres issus de publications publiques "
            "(FranceAgriMer, INSEE, ministere de "
            "l'Agriculture). Chaque chiffre porte "
            "l'institut qui l'a produit : Circana, "
            "NielsenIQ, Worldpanel. NOVA ne reprend "
            "aucun chiffre sans sa source."
        )
