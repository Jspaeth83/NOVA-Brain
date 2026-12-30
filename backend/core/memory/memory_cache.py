"""Shared business-memory cache, invalidated by document and routing changes."""
import threading
import time
from pathlib import Path
from typing import Any, Dict, Tuple
from backend.core.storage.workspace import Workspace

SUPPORTED = ('.xlsx', '.xlsm', '.xls', '.csv', '.pdf', '.docx', '.pptx', '.txt')


class MemoryCache:
    _lock = threading.Lock()
    _memory = None
    _fingerprint: Tuple = ()
    _builder = None
    _built_at: float = 0.0
    _builds: int = 0
    _hits: int = 0

    @classmethod
    def _documents_root(cls) -> Path:
        return Workspace.current().documents()

    @classmethod
    def fingerprint(cls) -> Tuple:
        workspace = Workspace.current()
        root = workspace.documents()
        entries = []
        if root.exists():
            for path in sorted(root.rglob('*')):
                if not path.is_file() or path.is_symlink() or path.suffix.lower() not in SUPPORTED:
                    continue
                try:
                    stat = path.stat()
                except OSError:
                    continue
                entries.append((str(path), stat.st_size, stat.st_mtime_ns))
        # User-confirmed classifications affect the same business results as
        # document content. Changes must invalidate the shared memory.
        routing = workspace.root() / 'import_decisions.json'
        try:
            if routing.is_file() and not routing.is_symlink():
                stat = routing.stat()
                entries.append((str(routing), stat.st_size, stat.st_mtime_ns))
        except OSError:
            pass
        return tuple(entries)

    @classmethod
    def memory(cls, force: bool = False):
        from backend.core.memory.universal_memory_builder_v3 import UniversalMemoryBuilderV3
        with cls._lock:
            current = cls.fingerprint()
            if cls._memory is not None and cls._fingerprint == current and not force:
                cls._hits += 1
                return cls._memory
            builder = UniversalMemoryBuilderV3()
            memory = builder.build()
            cls._builder = builder
            cls._memory = memory
            cls._fingerprint = cls.fingerprint()
            cls._built_at = time.time()
            cls._builds += 1
            return memory

    @classmethod
    def last_builder(cls):
        return cls._builder

    @classmethod
    def invalidate(cls) -> None:
        with cls._lock:
            cls._memory = None
            cls._fingerprint = ()
            cls._builder = None

    @classmethod
    def state(cls) -> Dict[str, Any]:
        current = cls.fingerprint()
        document_count = sum(1 for entry in current if Path(entry[0]).suffix.lower() in SUPPORTED)
        return {
            'cached': cls._memory is not None,
            'stale': cls._memory is not None and cls._fingerprint != current,
            'documents': document_count,
            'builds': cls._builds,
            'hits': cls._hits,
            'age_seconds': round(time.time() - cls._built_at, 1) if cls._built_at else 0.0,
        }
