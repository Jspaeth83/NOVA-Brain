"""
Cache PAR DOCUMENT de la memoire NOVA.

CE QUI EXISTAIT DEJA, ET SA LIMITE :

MemoryCache memorisait UNE memoire globale, validee par une
empreinte de l'ensemble des fichiers. Un seul import changeait
l'empreinte, donc on relisait les 329 documents pour en ajouter
un. C'est ce qui rend le demarrage long, et ce sera intenable
quand tous les documents du client seront importes.

CE QUE FAIT CE MODULE :

il memorise le RESULTAT DE LECTURE D'UN SEUL document, indexe
par son chemin, sa taille et sa date de modification. Un import
ne relit que le fichier importe ; les autres reprennent leur
contribution depuis le cache.

CE QU'EST LA CONTRIBUTION D'UN DOCUMENT :

  - les lignes de vente qu'il produit (jamais additionnees
    deux fois) ;
  - les produits qu'il ajoute au catalogue ;
  - l'etat de ses rapports : erreurs, feuilles ignorees, origine
    resolue, nature du document.

JUSTESSE DES CHIFFRES :

c'est la priorite absolue du logiciel, donc le cache est
"rejouable". Les lignes de vente rejouees sont exactement les
lignes produites lors de la lecture, et les montants sont
reverifies par la meme passe anti-aberration qu'une lecture
fraiche. Le cache ne doit jamais pouvoir faire diverger un
chiffre : en cas de doute (version de lecteur differente,
contribution illisible), il est ignore et le document est relu.

Les contributions sont ecrites dans un fichier JSON sous le
dossier de configuration de NOVA, jamais dans les documents.
"""

import json
import threading
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List

from backend.core.storage.workspace import (
    Workspace,
)


class DocumentCache:

    #
    # A incrementer des qu'un lecteur change de logique :
    # les contributions ecrites par une version anterieure sont
    # alors ignorees, et les documents sont relus une fois.
    # C'est ce qui garantit qu'une correction du lecteur
    # s'applique vraiment, au lieu de rester masquee par un
    # cache devenu faux.
    #

    VERSION = 1

    FILE_NAME = "lecture_cache.json"

    _lock = threading.Lock()

    _entries: Dict[str, Any] = None

    _loaded = False

    _hits = 0

    _misses = 0

    #
    # --------------------------------------------------
    # Emplacement

    @classmethod
    def _path(cls) -> Path:

        return Workspace.current().config_file(
            cls.FILE_NAME
        )

    #
    # --------------------------------------------------
    # Signature d'un document

    @classmethod
    def signature(cls, path: Path) -> Dict[str, Any]:

        """
        Ce qui identifie un document : son chemin, sa taille et
        sa date de modification. Une modification sans
        changement de nom la fait changer, et c'est voulu.
        """

        try:

            stat = path.stat()

        except OSError:

            return {
                "path": str(path),
                "size": -1,
                "mtime": -1.0,
            }

        return {
            "path": str(path),
            "size": int(stat.st_size),
            "mtime": round(stat.st_mtime, 3),
        }

    @classmethod
    def _key(cls, path: Path) -> str:

        return str(Path(path))

    #
    # --------------------------------------------------
    # Chargement / sauvegarde

    @classmethod
    def load(cls) -> Dict[str, Any]:

        if cls._loaded:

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

        if not isinstance(payload, dict):

            return cls._entries

        if payload.get("version") != cls.VERSION:

            #
            # Lecteur different : on repart d'un cache vide.
            # Aucun chiffre ne peut etre servi par une version
            # dont on ne connait pas la logique.
            #

            return cls._entries

        entries = payload.get("documents")

        if isinstance(entries, dict):

            cls._entries = entries

        return cls._entries

    @classmethod
    def save(cls) -> None:

        if not cls._loaded:

            return

        try:

            path = cls._path()

        except Exception:

            return

        try:

            path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            path.write_text(
                json.dumps(
                    {
                        "version": cls.VERSION,
                        "documents": (
                            cls._entries or {}
                        ),
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )

        except Exception:

            #
            # Un cache non ecrit n'est pas une panne : la
            # prochaine analyse relira les documents. On ne fait
            # jamais echouer l'application pour un cache.
            #

            return

    #
    # --------------------------------------------------
    # Lecture

    @classmethod
    def get(
        cls,
        path: Path,
    ):

        """
        La contribution memorisee, ou None si le document est
        nouveau, modifie, ou absent du cache.
        """

        entries = cls.load()

        key = cls._key(path)

        entry = entries.get(key)

        if not isinstance(entry, dict):

            cls._misses += 1

            return None

        if entry.get("signature") != cls.signature(path):

            cls._misses += 1

            return None

        contribution = entry.get("contribution")

        if not isinstance(contribution, dict):

            cls._misses += 1

            return None

        cls._hits += 1

        return contribution

    @classmethod
    def put(
        cls,
        path: Path,
        contribution: Dict[str, Any],
    ) -> None:

        entries = cls.load()

        entries[cls._key(path)] = {
            "signature": cls.signature(path),
            "contribution": contribution,
        }

    @classmethod
    def keep_only(
        cls,
        paths: List[Path],
    ) -> None:

        """
        Retire du cache les documents qui ne sont plus la. Sans
        cela, le fichier grossirait indefiniment au fil des
        imports et des suppressions.
        """

        entries = cls.load()

        alive = {
            cls._key(Path(item))
            for item in paths
        }

        for key in list(entries):

            if key not in alive:

                entries.pop(key, None)

    #
    # --------------------------------------------------
    # Etat

    @classmethod
    def clear(cls) -> None:

        cls.load()

        cls._entries = {}

        cls._hits = 0

        cls._misses = 0

        cls.save()

    @classmethod
    def state(cls) -> Dict[str, Any]:

        entries = cls.load()

        return {
            "version": cls.VERSION,
            "cached_documents": len(
                entries or {}
            ),
            "hits": cls._hits,
            "misses": cls._misses,
            "file": str(cls._path()),
        }
