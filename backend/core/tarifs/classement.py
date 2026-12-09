"""
Corrections de classement, faites par l'utilisateur.

POURQUOI CE FICHIER EXISTE :

aucun lecteur ne peut deviner l'univers d'un document qui ne le
dit nulle part. Un tarif de vins peut n'annoncer que des cepages
(c'est le cas de Horcher), et un tarif dont l'en-tete est un logo
en image n'a aucun fournisseur lisible. Inventer une regle pour
ces cas classerait d'autres fichiers de travers.

L'utilisateur corrige donc lui-meme, par le menu : il deplace un
produit d'un univers ou d'un fournisseur vers le bon, et le
logiciel s'en souvient. C'est ce qui rend NOVA vendable : chaque
agent commercial range ses fichiers a sa facon, ajuste une fois,
and n'ajuste plus.

CE QUE LA CORRECTION NE FAIT JAMAIS :

elle deplace un CLASSEMENT. Elle ne touche ni un prix, ni un
total, ni un chiffre d'affaires. Deplacer un produit de "Soft"
vers "Bières" change ou il s'affiche, pas ce qu'il vaut.

OU ELLE EST RANGEE :

dans la configuration de NOVA, jamais dans les documents
importes. Un fichier fournisseur ne doit pas etre modifie : il
appartient au fournisseur.

LA CLE EST STABLE :

le nom du document et le nom du produit, normalises. Deux
ecritures du meme produit ("AMBREE DU COLOMBIER 33cl" et
"Ambree du colombier 33CL") donnent la meme cle. Un reimport du
meme tarif garde donc la correction.
"""

import json
import re
import threading
import unicodedata
from typing import Any
from typing import Dict
from typing import Optional

from backend.core.storage.workspace import (
    Workspace,
)


class Classement:

    FILE_NAME = "corrections_classement.json"

    _lock = threading.Lock()

    _entries: Optional[Dict[str, Any]] = None

    _loaded = False

    #
    # --------------------------------------------------
    # Emplacement

    @classmethod
    def _path(cls):

        return Workspace.current().config_file(
            cls.FILE_NAME
        )

    @classmethod
    def _normalize(cls, value: str) -> str:

        folded = unicodedata.normalize(
            "NFKD", str(value or "")
        )

        without_accents = "".join(
            c for c in folded
            if not unicodedata.combining(c)
        )

        return re.sub(
            r"[^a-z0-9]+",
            "-",
            without_accents.lower(),
        ).strip("-")

    @classmethod
    def key_for(
        cls,
        document: str,
        name: str,
    ) -> str:

        """
        La cle d'une correction : document + produit, normalises.
        C'est elle qui la fait survivre a un reimport.
        """

        return (
            f"{cls._normalize(document)}"
            f"::{cls._normalize(name)}"
        )

    #
    # --------------------------------------------------
    # Chargement / sauvegarde

    @classmethod
    def load(cls) -> Dict[str, Any]:

        if cls._loaded and cls._entries is not None:

            return cls._entries

        cls._entries = {}

        cls._loaded = True

        try:

            path = cls._path()

        except Exception:

            return cls._entries

        if not path.exists():

            return cls._entries

        try:

            payload = json.loads(
                path.read_text(encoding="utf-8")
            )

        except Exception:

            return cls._entries

        if isinstance(payload, dict):

            entries = payload.get("corrections")

            if isinstance(entries, dict):

                cls._entries = entries

        return cls._entries

    @classmethod
    def save(cls) -> None:

        if not cls._loaded:

            return

        try:

            path = cls._path()

            path.parent.mkdir(
                parents=True, exist_ok=True
            )

            path.write_text(
                json.dumps(
                    {
                        "corrections": (
                            cls._entries or {}
                        )
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

        except Exception:

            #
            # Une correction non ecrite n'est pas une panne : elle
            # ne s'appliquera simplement pas a la prochaine
            # analyse. On ne fait jamais echouer l'application
            # pour cela.
            #

            return

    #
    # --------------------------------------------------
    # Lecture

    @classmethod
    def get(
        cls,
        document: str,
        name: str,
    ) -> Dict[str, Any]:

        entries = cls.load()

        key = cls.key_for(document, name)

        entry = entries.get(key)

        if not isinstance(entry, dict):

            return {}

        return entry

    @classmethod
    def apply_to(
        cls,
        product: Dict[str, Any],
    ) -> Dict[str, Any]:

        """
        Applique une correction a un produit, s'il en existe une.

        Ne touche QUE l'univers et le fournisseur. Aucun prix,
        aucun total, aucun chiffre n'est modifie.
        """

        entry = cls.get(
            product.get("document", ""),
            product.get("name", ""),
        )

        if not entry:

            return product

        allowed = (
            "univers",
            "supplier",
            "family",
            "color",
        )

        for field in allowed:

            value = entry.get(field)

            if value:

                product[field] = value

        product["corrected"] = True

        return product

    #
    # --------------------------------------------------
    # Ecriture

    @classmethod
    def set(
        cls,
        document: str,
        name: str,
        **fields: Any,
    ) -> Dict[str, Any]:

        """
        Enregistre une correction. Seuls les champs de classement
        sont acceptes : une correction ne peut pas changer un
        prix.
        """

        allowed = (
            "univers",
            "supplier",
            "family",
            "color",
        )

        entry: Dict[str, Any] = {}

        for field in allowed:

            value = fields.get(field)

            if value:

                entry[field] = str(value).strip()

        entries = cls.load()

        key = cls.key_for(document, name)

        with cls._lock:

            if entry:

                entries[key] = entry

            else:

                entries.pop(key, None)

        cls.save()

        return entry

    @classmethod
    def forget(
        cls,
        document: str,
        name: str,
    ) -> None:

        entries = cls.load()

        key = cls.key_for(document, name)

        with cls._lock:

            entries.pop(key, None)

        cls.save()

    @classmethod
    def clear(cls) -> None:

        cls.load()

        cls._entries = {}

        cls.save()

    @classmethod
    def state(cls) -> Dict[str, Any]:

        entries = cls.load()

        return {
            "corrections": len(entries or {}),
            "file": str(cls._path()),
        }
