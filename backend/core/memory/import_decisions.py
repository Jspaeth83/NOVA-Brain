"""Document routing choices, tied to file content and stored outside configuration.

A category is metadata, not proof of turnover. Consumers must still validate
business facts before adding revenue or commission.
"""
import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from backend.core.memory.document_routing_preview import ROUTES

ALLOWED_KINDS = frozenset(ROUTES)


def validate_decisions(selected: list[str], decisions: dict[str, str]) -> None:
    if not isinstance(decisions, dict) or any(key not in selected or kind not in ALLOWED_KINDS for key, kind in decisions.items()):
        raise ValueError("Catégories de documents invalides")


def _digest(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            sha.update(chunk)
    return sha.hexdigest()


def load_decisions(workspace) -> dict:
    root = workspace.root().resolve()
    destination = root / 'import_decisions.json'
    if not destination.exists():
        return {}
    data = json.loads(destination.read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        raise ValueError('Registre de classement invalide')
    return data


def confirmed_kind(workspace, path: Path) -> str | None:
    """Ignore stale, deleted, modified, malformed or outside-root records."""
    root = workspace.root().resolve()
    candidate = path.resolve()
    if root not in candidate.parents or not candidate.is_file():
        return None
    key = candidate.relative_to(root).as_posix()
    try:
        entry = load_decisions(workspace).get(key)
        if not isinstance(entry, dict) or entry.get('origin') != 'user_confirmed':
            return None
        if entry.get('kind') not in ALLOWED_KINDS or not isinstance(entry.get('sha256'), str):
            return None
        if not hashlib.compare_digest(entry['sha256'], _digest(candidate)):
            return None
        return entry['kind']
    except (OSError, ValueError, TypeError):
        return None


def save_decisions(workspace, entries: list[dict]) -> Path:
    root = workspace.root().resolve()
    destination = root / 'import_decisions.json'
    previous = load_decisions(workspace)
    updates = {}
    for entry in entries:
        path = Path(entry['path']).resolve()
        if root not in path.parents or not path.is_file():
            raise ValueError('Document hors de l espace NOVA')
        kind = entry['kind']
        if kind not in ALLOWED_KINDS:
            raise ValueError('Catégorie inconnue')
        updates[path.relative_to(root).as_posix()] = {
            'kind': kind, 'origin': 'user_confirmed', 'sha256': _digest(path)
        }
    previous.update(updates)
    with NamedTemporaryFile(mode='w', encoding='utf-8', dir=root, prefix='.routing-', suffix='.tmp', delete=False) as stream:
        temp = Path(stream.name)
        json.dump(previous, stream, ensure_ascii=False, indent=2)
    try:
        os.replace(temp, destination)
    finally:
        temp.unlink(missing_ok=True)
    return destination
