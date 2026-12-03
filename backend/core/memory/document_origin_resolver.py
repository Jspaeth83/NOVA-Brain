"""
Origine d'un document : fournisseur et maison.

Un document importe depuis un dossier structure porte deja son
information :

    vault/Suppliers/GSA/Burgondie/Burgondie 2026.pdf
                     |    |
             fournisseur  maison (ou gamme)

Le chemin est donc la SOURCE DE VERITE, et il l'emporte sur ce
que dit le contenu.

Trois niveaux, du plus sur au plus faible :

    1. dossier Suppliers/<Fournisseur>/... -> fournisseur ;
       sous-dossier suivant -> maison ;
    2. a defaut, en-tete du document : nom, adresse ou email qui
       correspond a un fournisseur deja connu ;
    3. a defaut, titre de section interne : il devient une MAISON
       rattachee au fournisseur du document, jamais un
       fournisseur distinct.

Les dossiers techniques (Imports, Documents, Suppliers,
Customers, Inbox, Divers) ne sont jamais pris pour un
fournisseur.
"""

import re
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List
from typing import Optional
import unicodedata


class DocumentOriginResolver:

    SUPPLIER_ROOTS = (
        "suppliers",
        "fournisseurs",
    )

    TECHNICAL_FOLDERS = (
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
    )

    #
    # Un email ou un domaine dans le document peut identifier le
    # fournisseur quand le chemin ne dit rien.
    #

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

        return part.lower() in (
            self.TECHNICAL_FOLDERS
        )

    def _clean_folder(self, part: str) -> str:

        """
        Un nom de dossier peut porter une extension ou un suffixe
        technique : "GSA - Tarifs 2026" reste GSA.
        """

        name = str(part).strip()

        if not name:
            return ""

        name = re.sub(
            r"[-_]+\s*(tarifs?|prix|catalogue|docs?|documents?)\s*\d*$",
            "",
            name,
            flags=re.IGNORECASE,
        ).strip(
            " -_"
        )

        return name

    def from_path(
        self,
        path: Any,
        known_suppliers: Optional[
            List[str]
        ] = None,
    ) -> Dict[str, str]:

        result = {
            "supplier": "",
            "house": "",
            "source": "",
        }

        try:

            parts = list(
                Path(str(path)).parts
            )

        except Exception:

            return result

        #
        # Retire le nom du fichier
        #

        folders = parts[:-1]

        index = None

        for position, part in enumerate(
            folders
        ):

            if part.lower() in (
                self.SUPPLIER_ROOTS
            ):

                index = position

                break

        if index is not None:

            supplier = ""

            house = ""

            candidates = [
                self._clean_folder(p)
                for p in folders[
                    index + 1 :
                ]
            ]

            candidates = [
                c
                for c in candidates
                if c
                and not self._is_technical(c)
            ]

            if candidates:

                supplier = candidates[0]

            if len(candidates) >= 2:

                house = candidates[1]

            if supplier:

                return {
                    "supplier": supplier,
                    "house": house,
                    "source": "chemin",
                }

        #
        # Pas de dossier Suppliers : on tente le nom du dossier
        # parent, s'il n'est pas technique et s'il correspond a un
        # fournisseur connu.
        #

        if known_suppliers:

            known = {
                self._normalize(name): name
                for name in known_suppliers
                if name
            }

            for part in reversed(folders):

                if self._is_technical(part):
                    continue

                cleaned = self._clean_folder(part)

                key = self._normalize(cleaned)

                if key in known:

                    position = folders.index(
                        part
                    )

                    following = [
                        self._clean_folder(p)
                        for p in folders[
                            position + 1 :
                        ]
                    ]

                    following = [
                        f
                        for f in following
                        if f
                        and not self._is_technical(
                            f
                        )
                    ]

                    return {
                        "supplier": known[key],
                        "house": (
                            following[0]
                            if following
                            else ""
                        ),
                        "source": "dossier connu",
                    }

        return result

    def from_content(
        self,
        content: str,
        known_suppliers: Optional[
            List[str]
        ] = None,
    ) -> Dict[str, str]:

        """
        Cherche un fournisseur connu dans l'en-tete du document :
        premier email, premier nom de societe en capitales.
        """

        result = {
            "supplier": "",
            "house": "",
            "source": "",
        }

        if not content or not known_suppliers:
            return result

        head = "\n".join(
            content.splitlines()[:25]
        )

        known = {
            self._normalize(name): name
            for name in known_suppliers
            if name
        }

        #
        # 1. email present dans l'en-tete
        #

        email = self.EMAIL.search(head)

        if email:

            domain = self._normalize(
                email.group(1)
            )

            for key, name in known.items():

                token = key.replace(
                    " ",
                    "",
                )

                if token and token in domain.replace(
                    " ",
                    "",
                ):

                    return {
                        "supplier": name,
                        "house": "",
                        "source": "email",
                    }

        #
        # 2. nom connu present dans l'en-tete
        #

        normalized_head = self._normalize(
            head
        )

        best = ""

        best_length = 0

        for key, name in known.items():

            if len(key) < 3:
                continue

            if key in normalized_head:

                if len(key) > best_length:

                    best = name

                    best_length = len(key)

        if best:

            return {
                "supplier": best,
                "house": "",
                "source": "en-tete",
            }

        return result

    def resolve(
        self,
        path: Any,
        content: str = "",
        known_suppliers: Optional[
            List[str]
        ] = None,
    ) -> Dict[str, str]:

        from_path = self.from_path(
            path,
            known_suppliers,
        )

        if from_path["supplier"]:

            return from_path

        from_content = self.from_content(
            content,
            known_suppliers,
        )

        if from_content["supplier"]:

            return from_content

        return {
            "supplier": "",
            "house": "",
            "source": "",
        }
