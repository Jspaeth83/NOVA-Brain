from pathlib import Path
from backend.core.memory.memory_cache import MemoryCache
from backend.core.storage.workspace import Workspace


def test_routing_registry_changes_cache_fingerprint(tmp_path: Path, monkeypatch):
    class FakeWorkspace:
        def root(self):
            return tmp_path
        def documents(self):
            return tmp_path / 'documents'
    monkeypatch.setattr(Workspace, 'current', classmethod(lambda cls: FakeWorkspace()))
    first = MemoryCache.fingerprint()
    (tmp_path / 'import_decisions.json').write_text('{}', encoding='utf-8')
    second = MemoryCache.fingerprint()
    assert first != second
    assert MemoryCache.state()['documents'] == 0
