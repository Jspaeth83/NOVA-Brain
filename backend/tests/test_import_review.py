from pathlib import Path
from fastapi import HTTPException
from backend.api.routes.import_review import _candidates


def test_candidates_include_only_supported_files(tmp_path: Path):
    (tmp_path / 'tarif.pdf').write_bytes(b'document')
    (tmp_path / 'script.exe').write_bytes(b'executable')
    assert list(_candidates(tmp_path)) == ['tarif.pdf']


def test_preview_is_non_mutating(tmp_path: Path):
    from backend.core.memory.document_routing_preview import preview_documents
    (tmp_path / 'devis.pdf').write_bytes(b'original')
    before = (tmp_path / 'devis.pdf').read_bytes()
    result = preview_documents([{'name': 'devis.pdf'}])
    assert result[0]['selected'] is False
    assert (tmp_path / 'devis.pdf').read_bytes() == before
