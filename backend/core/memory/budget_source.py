"""
Source des chiffres du Centre : le classeur de pilotage.

POURQUOI CE MODULE :

le lecteur de pilotage (budget_reader) donne les vrais chiffres —
238 lignes, 243 079,83 de CA, 18 224,54 de commissions, 2 191,35
de reste a percevoir — mais le Centre lisait encore la memoire
generale, celle qui a produit 74 268 milliards.

Ce module trouve le classeur de pilotage parmi les documents et
rend ses chiffres. Il ne touche pas a la memoire generale : il la
remplace seulement pour les compteurs financiers.

LE MEME PRINCIPE QUE LE CACHE PAR DOCUMENT :

lire un classeur de 37 feuilles prend environ une minute. Chaque
resultat est donc memorise sur disque, identifie par le chemin, la
taille et la date du fichier. Un classeur inchange n'est jamais
relu, meme apres un redemarrage.

CHOIX DU CLASSEUR : celui qui porte le plus de lignes de vente.
Aucun nom de fichier n'est code en dur.
"""

import threading
from pathlib import Path
from typing import Any
from typing import Dict
from typing import Optional

from backend.core.memory.budget_reader import (
    profitability,
    read_budget,
)
from backend.core.storage.workspace import (
    Workspace,
)

CACHE_NAME = "budget_cache.json"

VERSION = 2

EXCEL = (".xlsx", ".xlsm")

_lock = threading.Lock()

_worker = None


def _signature(path: Path) -> Optional[list]:

    try:

        stat = path.stat()

    except OSError:

        return None

    return [stat.st_size, round(stat.st_mtime, 3)]


def _load_cache(workspace) -> Dict[str, Any]:

    data = workspace.read_config(CACHE_NAME, {}) or {}

    if data.get("version") != VERSION:

        return {"version": VERSION, "files": {}}

    data.setdefault("files", {})

    return data


def _summary(report: Dict[str, Any]) -> Dict[str, Any]:

    """Ce qu'on garde d'un classeur : les totaux, pas les lignes."""

    paid = sum(
        entry.get("paid", 0.0)
        for entry in report.get("months", {}).values()
    )

    return {
        "count": report.get("count", 0),
        "revenue": report.get("revenue", 0.0),
        "commission": report.get("commission", 0.0),
        "unpaid": report.get("unpaid", 0.0),
        "paid": round(paid, 2),
        "sheet": report.get("sheet", ""),
        "negatives": report.get("negatives", 0),
        "profitability": profitability(report),
    }


def _excel_files(root: Path):

    for path in sorted(root.rglob("*")):

        if not path.is_file():

            continue

        if path.suffix.lower() not in EXCEL:

            continue

        if path.name.startswith("~$"):

            continue

        yield path


def _best(files: Dict[str, Any]) -> Optional[Dict[str, Any]]:

    best, best_path = None, ""

    for key, entry in files.items():

        summary = entry.get("summary") or {}

        if summary.get("count", 0) <= 0:

            continue

        if best is None or summary["count"] > best["count"]:

            best, best_path = summary, key

    if best is None:

        return None

    return {**best, "path": best_path, "name": Path(best_path).name}


def pilotage(force: bool = False) -> Optional[Dict[str, Any]]:

    """
    Les chiffres du classeur de pilotage, ou None s'il n'y en a pas.
    Bloquant : relit les classeurs nouveaux ou modifies.
    """

    workspace = Workspace.current()

    root = workspace.documents()

    if not root.exists():

        return None

    with _lock:

        cache = (
            {"version": VERSION, "files": {}}
            if force
            else _load_cache(workspace)
        )

        files = cache["files"]

        seen = set()

        changed = False

        for path in _excel_files(root):

            key = str(path)

            seen.add(key)

            signature = _signature(path)

            entry = files.get(key)

            if entry and entry.get("signature") == signature:

                continue

            try:

                summary = _summary(read_budget(key))

            except Exception as error:

                summary = {"count": 0, "error": type(error).__name__}

            files[key] = {"signature": signature, "summary": summary}

            changed = True

        for key in list(files):

            if key not in seen:

                del files[key]

                changed = True

        if changed or force:

            workspace.write_config(CACHE_NAME, cache)

    return _best(files)


def _is_stale() -> bool:

    workspace = Workspace.current()

    root = workspace.documents()

    if not root.exists():

        return False

    files = _load_cache(workspace).get("files", {})

    present = set()

    for path in _excel_files(root):

        key = str(path)

        present.add(key)

        entry = files.get(key)

        if not entry or entry.get("signature") != _signature(path):

            return True

    return set(files) != present


def pilotage_nowait() -> Dict[str, Any]:

    """
    {"data": chiffres ou None, "reading": lecture en cours ?}

    Le Centre abandonne un appel apres 8 secondes : une lecture
    bloquante d'une minute ferait echouer le premier affichage. On
    rend donc ce que le cache disque connait deja, et on lance la
    lecture en arriere-plan si un classeur est nouveau ou modifie.
    """

    global _worker

    try:

        stale = _is_stale()

    except Exception:

        stale = False

    if stale and (_worker is None or not _worker.is_alive()):

        _worker = threading.Thread(target=pilotage, daemon=True)

        _worker.start()

    reading = _worker is not None and _worker.is_alive()

    files = _load_cache(Workspace.current()).get("files", {})

    return {"data": _best(files), "reading": reading}


def clear() -> None:

    with _lock:

        Workspace.current().write_config(
            CACHE_NAME, {"version": VERSION, "files": {}}
        )
