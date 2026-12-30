import json
from pathlib import Path
import pytest
from backend.core.memory.import_decisions import validate_decisions, save_decisions


def test_rejects_unselected_or_unknown_category():
    with pytest.raises(ValueError):
        validate_decisions(['a.pdf'], {'b.pdf': 'facture'})
    with pytest.raises(ValueError):
        validate_decisions(['a.pdf'], {'a.pdf': 'invented_category'})


def test_persists_only_confirmed_real_files(tmp_path: Path):
    class Workspace:
        def root(self):
            return tmp_path
    file = tmp_path / 'documents' / 'imports' / 'tarif.pdf'
    file.parent.mkdir(parents=True)
    file.write_bytes(b'document')
    save_decisions(Workspace(), [{'path': str(file), 'kind': 'tarif'}])
    data = json.loads((tmp_path / 'import_decisions.json').read_text(encoding='utf-8'))
    assert data['documents/imports/tarif.pdf']['kind'] == 'tarif'
    assert data['documents/imports/tarif.pdf']['origin'] == 'user_confirmed'
