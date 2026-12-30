from pathlib import Path
from backend.api.routes.import_review import _inspect
from backend.core.memory.document_kind_classifier import DocumentKindClassifier


class StubManager:
    def get_extractor(self, record):
        return object()
    def extract(self, record):
        return 'bon de commande numero de commande votre commande'


def test_content_can_inform_preview(tmp_path: Path):
    path = tmp_path / 'piece.txt'
    path.write_text('bon de commande', encoding='utf-8')
    result = _inspect('piece.txt', path, tmp_path, StubManager(), DocumentKindClassifier())
    assert result['kind'] == 'commande'
    assert result['suggested_tab'] == 'commandes'
    assert result['extraction_status'] == 'read'
    assert result['requires_review'] is True
    assert result['imported'] is False


def test_failed_extraction_is_not_silently_accepted(tmp_path: Path):
    path = tmp_path / 'opaque.pdf'
    path.write_bytes(b'not a pdf')
    class Broken(StubManager):
        def extract(self, record):
            raise ValueError('bad document')
    result = _inspect('opaque.pdf', path, tmp_path, Broken(), DocumentKindClassifier())
    assert result['extraction_status'] == 'extraction_failed'
    assert result['requires_review'] is True
