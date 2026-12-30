from pathlib import Path
from backend.core.memory.import_decisions import confirmed_kind, save_decisions


class Workspace:
    def __init__(self, root):
        self._root = root
    def root(self):
        return self._root


def test_confirmed_category_requires_unchanged_document(tmp_path: Path):
    workspace = Workspace(tmp_path)
    document = tmp_path / 'documents' / 'imports' / 'document.pdf'
    document.parent.mkdir(parents=True)
    document.write_bytes(b'original')
    save_decisions(workspace, [{'path': str(document), 'kind': 'facture'}])
    assert confirmed_kind(workspace, document) == 'facture'
    document.write_bytes(b'changed')
    assert confirmed_kind(workspace, document) is None
    document.unlink()
    assert confirmed_kind(workspace, document) is None


def test_outside_root_never_receives_override(tmp_path: Path):
    workspace = Workspace(tmp_path / 'nova')
    workspace.root().mkdir()
    outside = tmp_path / 'outside.pdf'
    outside.write_bytes(b'data')
    assert confirmed_kind(workspace, outside) is None
