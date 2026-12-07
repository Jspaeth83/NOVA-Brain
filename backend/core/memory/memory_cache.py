"""
Cache de la memoire NOVA.

PROBLEME RESOLU : chaque onglet relisait l'integralite du vault a
chaque appel. Ouvrir cinq onglets declenchait cinq analyses
completes des memes documents — plusieurs secondes chacune, pour
un resultat identique. C'est ce qui donnait l'impression d'un
logiciel lent.

PRINCIPE : une analyse, partagee par tous les appelants. Le cache
memorise le resultat ET une empreinte des documents lus. Si les
documents n'ont pas change, on rend le resultat memorise. S'ils
ont change, on recalcule.

INVALIDATION :

  - automatique, quand l'empreinte des documents change
    (import, suppression, remplacement d'un fichier) ;
  - manuelle, par POST /refresh, qui force un recalcul.

L'empreinte est le chemin, la taille et la date de modification de
chaque document : c'est peu couteux et fiable, y compris quand
l'utilisateur remplace un fichier sans changer son nom.
"""

import threading
import time
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List
from typing import Tuple

from backend.core.storage.workspace import (
    Workspace,
)


SUPPORTED = (
    ".xlsx",
    ".xlsm",
    ".xls",
    ".csv",
    ".pdf",
    ".docx",
    ".pptx",
    ".txt",
)


class MemoryCache:

    """
    Analyse partagee : une seule execution, plusieurs lecteurs.

    Le verrou empeche deux onglets ouverts en meme temps de lancer
    deux analyses concurrentes sur les memes documents. Le second
    appelant attend le premier au lieu de refaire le travail.
    """

    _lock = threading.Lock()

    _memory = None

    _fingerprint: Tuple = ()

    _builder = None

    _built_at: float = 0.0

    _builds: int = 0

    _hits: int = 0

    #
    # --------------------------------------------------
    # Empreinte des documents

    @classmethod
    def _documents_root(cls) -> Path:

        return Workspace.current().documents()

    @classmethod
    def fingerprint(cls) -> Tuple:

        """
        Signature des documents presents : chemin, taille, date
        de modification. Un import, une suppression ou un
        remplacement la fait changer.
        """

        root = cls._documents_root()

        if not root.exists():

            return ()

        entries: List[Tuple[str, int, float]] = []

        for path in sorted(root.rglob("*")):

            if not path.is_file():

                continue

            if path.suffix.lower() not in SUPPORTED:

                continue

            try:

                stat = path.stat()

            except OSError:

                continue

            entries.append(
                (
                    str(path),
                    stat.st_size,
                    round(stat.st_mtime, 3),
                )
            )

        return tuple(entries)

    #
    # --------------------------------------------------
    # Analyse partagee

    @classmethod
    def memory(cls, force: bool = False):

        """
        Rend la memoire metier, en la calculant seulement si
        necessaire.
        """

        from backend.core.memory.universal_memory_builder_v3 import (
            UniversalMemoryBuilderV3,
        )

        with cls._lock:

            current = cls.fingerprint()

            fresh = (
                cls._memory is not None
                and cls._fingerprint == current
                and not force
            )

            if fresh:

                cls._hits += 1

                return cls._memory

            builder = UniversalMemoryBuilderV3()

            memory = builder.build()

            cls._builder = builder
            cls._memory = memory
            cls._fingerprint = current
            cls._built_at = time.time()
            cls._builds += 1

            return memory

    @classmethod
    def last_builder(cls):

        """
        Le constructeur de la derniere analyse. Il porte les
        rapports de lecture (documents lus, fusions, erreurs) que
        les vues de diagnostic affichent.
        """

        return cls._builder

    @classmethod
    def invalidate(cls) -> None:

        """Force un recalcul au prochain appel."""

        with cls._lock:

            cls._memory = None

            cls._fingerprint = ()

    @classmethod
    def state(cls) -> Dict[str, Any]:

        """Etat du cache, tel que /diagnostic peut l'afficher."""

        current = cls.fingerprint()

        return {
            "cached": cls._memory is not None,
            "stale": (
                cls._memory is not None
                and cls._fingerprint != current
            ),
            "documents": len(current),
            "builds": cls._builds,
            "hits": cls._hits,
            "age_seconds": (
                round(time.time() - cls._built_at, 1)
                if cls._built_at
                else 0.0
            ),
        }
