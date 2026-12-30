from pathlib import Path
from backend.core.memory.document_kind_classifier import DocumentKindClassifier
from backend.core.memory.import_decisions import save_decisions
from backend.core.storage.workspace import Workspace


def test_confirmed_invoice_overrides_sales_columns(tmp_path: Path, monkeypatch):
    class FakeWorkspace:
        def root(self):
            return tmp_path
    workspace = FakeWorkspace()
    monkeypatch.setattr(Workspace, 'current', classmethod(lambda cls: workspace))
    path = tmp_path / 'documents' / 'suppliers' / 'report.xlsx'
    path.parent.mkdir(parents=True)
    path.write_bytes(b'original')
    save_decisions(workspace, [{'path': str(path), 'kind': 'facture'}])
    decision = DocumentKindClassifier().classify(path, roles=['revenue', 'commission'])
    assert decision == {'kind': 'facture', 'source': 'user_confirmed', 'commercial': False, 'tracked': True}
    path.write_bytes(b'updated')
    decision = DocumentKindClassifier().classify(path, roles=['revenue'])
    assert decision['source'] != 'user_confirmed'


def test_empty_unknown_document_is_not_commercial(tmp_path: Path):
    decision = DocumentKindClassifier().classify(tmp_path / 'opaque.pdf')
    assert decision['commercial'] is False
