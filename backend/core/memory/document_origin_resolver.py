"""
Origine d'un document : fournisseur et maison.

Le chemin est la source de verite, et la correspondance passe par
le REFERENTIEL de l'utilisateur, jamais par une liste codee en
dur.

Exemple reel :

    OneDrive/Fournisseurs/GMS/Go\u00fbts et Saveurs d'Aujourd'hui/
             Tarifs/Vins/Bourgogne/Burgondie 2026.pdf

L'utilisateur a declare dans son classeur :

    GOUTS ET SAVEURS D'AUJOURD'HUI -> GSA

Regle appliquee :

    1. on parcourt les dossiers du plus profond au plus haut ;
    2. CHAQUE dossier est d'abord confronte au REFERENTIEL : un
       dossier reconnu devient le fournisseur, meme s'il porte un
       nom qui figure aussi dans la liste technique. Le referentiel
       de l'utilisateur prime toujours ;
    3. le filtre technique ne s'applique qu'ensuite, pour qu'un
       dossier "Tarifs" ou "Imports" ne devienne pas fournisseur
       faute de mieux ;
    4. les dossiers sous le fournisseur deviennent la maison ;
    5. a defaut, l'en-tete du document est interroge.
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
        "gms",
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

        known = {}

        for name in known_suppliers or []:

            if not name:
                continue

            known[
                self._normalize(name)
            ] = name

        #
        # PASSE 1 : le referentiel d'abord, sur TOUS les dossiers,
        # du plus profond au plus haut. Un dossier reconnu par
        # l'utilisateur est un fournisseur, qu'il porte ou non un
        # nom figurant dans la liste technique.
        #

        for position in range(
            len(folders) - 1,
            -1,
            -1,
        ):

            cleaned = self._clean_folder(
                folders[position]
            )

            if not cleaned:
                continue

            supplier = ""

            if registry is not None:

                supplier = registry.resolve_folder(
                    cleaned
                )

            if not supplier:

                key = self._normalize(cleaned)

                if key in known:

                    supplier = known[key]

                else:

                    for candidate, name in (
                        known.items()
                    ):

                        if (
                            len(candidate) >= 4
                            and candidate in key
                        ):

                            supplier = name

                            break

            if not supplier:
                continue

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
        # PASSE 2 : aucun dossier reconnu. On retombe sur le premier
        # sous-dossier d'une racine de fournisseurs, en ecartant les
        # dossiers techniques.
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

        known = {}

        for name in known_suppliers or []:

            if not name:
                continue

            known[
                self._normalize(name)
            ] = name

        if registry is not None:

            for key, canonical in (
                registry.aliases.items()
            ):

                known.setdefault(
                    key,
                    canonical,
                )

        if not known:

            return empty

        head = "\n".join(
            content.splitlines()[:25]
        )

        email = self.EMAIL.search(head)

        if email:

            domain = self._normalize(
                email.group(1)
            ).replace(" ", "")

            for key, canonical in (
                known.items()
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

        normalized_head = self._normalize(
            head
        )

        best = ""

        best_length = 0

        for key, canonical in known.items():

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
