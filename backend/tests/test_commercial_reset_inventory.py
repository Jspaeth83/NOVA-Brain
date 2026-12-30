from pathlib import Path
from scripts.preview_commercial_reset import inventory


def test_inventory_does_not_modify_or_delete(tmp_path: Path):
    document = tmp_path / 'documents' / 'imports' / 'original.pdf'
    document.parent.mkdir(parents=True)
    document.write_bytes(b'original')
    config = tmp_path / 'config' / 'settings.json'
    config.parent.mkdir()
    config.write_text('{}')
    result = inventory(tmp_path)
    assert result == [{'relative': 'documents/imports/original.pdf', 'bytes': 8}]
    assert document.read_bytes() == b'original'
    assert config.read_text() == '{}'
