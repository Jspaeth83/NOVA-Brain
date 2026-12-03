"""
Origine d'un document : fournisseur et maison.

Le chemin est la source de verite, mais une arborescence reelle
ne nomme pas toujours le fournisseur au premier niveau :

    OneDrive/Fournisseurs/GMS/Go\u00fbts et Saveurs d'Aujourd'hui/
             Tarifs/Vins/Bourgogne/Burgondie 2026.pdf

Ici le fournisseur est GSA, ecrit "Go\u00fbts et Saveurs
d'Aujourd'hui" au troisieme niveau. Coder "GMS = GSA" serait une
exception propre a un seul utilisateur.

Regle appliquee :

    1. on parcourt TOUS les dossiers du chemin, du plus profond
       au plus haut ;
    2. chacun est confronte au referentiel de l'utilisateur
       (les alias declares dans son classeur), puis aux
       fournisseurs deja connus ;
    3. le premier qui correspond devient le fournisseur ;
    4. les dossiers situes SOUS lui deviennent la maison ;
    5. a defaut, l'en-tete du document est interroge ;
    6. les dossiers techniques ne sont jamais un fournisseur.

C'est le referentiel de l'utilisateur qui tranche, pas une liste
codee en dur. Aucun nom propre n'entre dans ce module.
"""

import re
import unicodedata
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List
from typing import Optional


class DocumentOriginResolver:

    VENDOR_ROOTS = (
        "suppliers",
        "fournisseurs",
        "fournisseur",
    )

    TECHNICAL = (
        "imports",
        "import",
        "documents",
        "document",
        "inbox",
        "divers",
        "temp",
        "tmp",
        "vault",
        "archives",
        "archive",
        "customers",
        "clients",
        "pricing",
        "contracts",
        "catalogues",
        "catalogue",
        "tests",
        "tarifs",
        "tarif",
        "vins",
        "spiritueux",
        "boissons",
        "ancien",
        "old",
        "attachments",
        "emails",
        "news",
        "promotions",
        "territory",
        "followsources",
        "intelligencecache",
    )

    EMAIL = re.compile(
        r"[\w.\-]+@([\w\-]+)",
        re.IGNORECASE,
    )

    def _normalize(self, value: Any) -> str:

        if value is None:
            return ""

        text = str(value).strip().upper()

        text = unicodedata.normalize(
            "NFKD",
            text,
        )

        text = "".join(
            c for c in text
            if not unicodedata.combining(c)
        )

        return re.sub(
            r"\s+",
            " ",
            re.sub(r"[^A-Z0-9]+", " ", text),
        ).strip()

    def _is_technical(self, part: str) -> bool:

        return part.strip().lower() in (
            self.TECHNICAL
        )

    def _clean_folder(self, part: str) -> str:

        name = str(part).strip()

        if not name:
            return ""

        name = re.sub(
            r"[-_]+\s*(tarifs?|prix|catalogue|docs?|documents?)"
            r"\s*\d*$",
            "",
            name,
            flags=re.IGNORECASE,
        ).strip(
            " -_"
        )

        return name

    #
    # --------------------------------------------------
    # Reference : alias declares + fournisseurs connus

    def _reference(
        self,
        registry=None,
        known_suppliers=None,
    ) -> Dict[str, str]:

        reference: Dict[str, str] = {}

        if known_suppliers:

            for name in known_suppliers:

                if not name:
                    continue

                reference[
                    self._normalize(name)
                ] = name

        if registry is not None:

            for key, canonical in (
                registry.aliases.items()
            ):

                reference.setdefault(
                    key,
                    canonical,
                )

        return reference

    def _match(
        self,
        folder: str,
        reference: Dict[str, str],
    ) -> str:

        """
        Confronte un dossier au referentiel.

        Correspondance exacte d'abord, puis inclusion : le dossier
        "Go\u00fbts et Saveurs d'Aujourd'hui" correspond a l'alias
        "GOUTS ET SAVEURS D AUJOURD HUI".
        """

        if not folder or not reference:
            return ""

        key = self._normalize(folder)

        if not key:
            return ""

        if key in reference:

            return reference[key]

        #
        # Inclusion, du plus long alias au plus court, pour eviter
        # qu'un alias court ne masque un alias precis.
        #

        for length in sorted(
            {
                len(candidate)
                for candidate in reference
                if len(candidate) >= 4
            },
            reverse=True,
        ):

            for candidate, canonical in (
                reference.items()
            ):

                if len(candidate) != length:
                    continue

                if candidate in key:

                    return canonical

        return ""

    #
    # --------------------------------------------------
    # Chemin

    def from_path(
        self,
        path: Any,
        known_suppliers: Optional[
            List[str]
        ] = None,
        registry=None,
    ) -> Dict[str, str]:

        empty = {
            "supplier": "",
            "house": "",
            "source": "",
        }

        try:

            parts = list(
                Path(str(path)).parts
            )

        except Exception:

            return empty

        folders = parts[:-1]

        if not folders:

            return empty

        reference = self._reference(
            registry,
            known_suppliers,
        )

        #
        # 1. On cherche, du plus profond au plus haut, un dossier
        #    qui corresponde au referentiel.
        #

        for position in range(
            len(folders) - 1,
            -1,
            -1,
        ):

            part = folders[position]

            if self._is_technical(part):
                continue

            cleaned = self._clean_folder(part)

            if not cleaned:
                continue

            supplier = self._match(
                cleaned,
                reference,
            )

            if not supplier:
                continue

            #
            # La maison est le premier dossier non technique
            # situe SOUS le fournisseur.
            #

            house = ""

            for following in folders[
                position + 1 :
            ]:

                if self._is_technical(following):
                    continue

                candidate = self._clean_folder(
                    following
                )

                if candidate:

                    house = candidate

                    break

            return {
                "supplier": supplier,
                "house": house,
                "source": "chemin",
            }

        #
        # 2. Aucune correspondance : si un dossier racine de
        #    fournisseurs existe, on prend le premier sous-dossier
        #    non technique, faute de mieux.
        #

        for position, part in enumerate(
            folders
        ):

            if part.lower() not in (
                self.VENDOR_ROOTS
            ):
                continue

            candidates = [
                self._clean_folder(p)
                for p in folders[
                    position + 1 :
                ]
            ]

            candidates = [
                c
                for c in candidates
                if c
                and not self._is_technical(c)
            ]

            if not candidates:
                continue

            return {
                "supplier": candidates[0],
                "house": (
                    candidates[1]
                    if len(candidates) >= 2
                    else ""
                ),
                "source": "chemin",
            }

        return empty

    #
    # --------------------------------------------------
    # En-tete du document

    def from_content(
        self,
        content: str,
        known_suppliers: Optional[
            List[str]
        ] = None,
        registry=None,
    ) -> Dict[str, str]:

        empty = {
            "supplier": "",
            "house": "",
            "source": "",
        }

        if not content:

            return empty

        reference = self._reference(
            registry,
            known_suppliers,
        )

        if not reference:

            return empty

        head = "\n".join(
            content.splitlines()[:25]
        )

        #
        # 1. email de l'en-tete, rapproche du nom du fournisseur
        #

        email = self.EMAIL.search(head)

        if email:

            domain = self._normalize(
                email.group(1)
            ).replace(" ", "")

            for key, canonical in (
                reference.items()
            ):

                token = key.replace(
                    " ",
                    "",
                )

                if token and token in domain:

                    return {
                        "supplier": canonical,
                        "house": "",
                        "source": "email",
                    }

        #
        # 2. nom connu present dans l'en-tete, le plus long
        #

        normalized_head = self._normalize(
            head
        )

        best = ""

        best_length = 0

        for key, canonical in (
            reference.items()
        ):

            if len(key) < 3:
                continue

            if (
                key in normalized_head
                and len(key) > best_length
            ):

                best = canonical

                best_length = len(key)

        if best:

            return {
                "supplier": best,
                "house": "",
                "source": "en-tete",
            }

        return empty

    #
    # --------------------------------------------------
    # Resolution complete

    def resolve(
        self,
        path: Any,
        content: str = "",
        known_suppliers: Optional[
            List[str]
        ] = None,
        registry=None,
    ) -> Dict[str, str]:

        from_path = self.from_path(
            path,
            known_suppliers,
            registry,
        )

        if from_path["supplier"]:

            return from_path

        from_content = self.from_content(
            content,
            known_suppliers,
            registry,
        )

        if from_content["supplier"]:

            return from_content

        return {
            "supplier": "",
            "house": "",
            "source": "",
        }
