from backend.core.memory.document_routing_preview import preview_documents


def test_preview_never_imports_or_selects():
    result = preview_documents([{"name": "tarifs.pdf", "content": "prix unitaire"}])
    assert len(result) == 1
    assert result[0]["suggested_tab"] == "tarifs_et_produits"
    assert result[0]["selected"] is False
    assert result[0]["imported"] is False


def test_unknown_document_requires_user_review():
    result = preview_documents([{"name": "piece_opaque.pdf"}])
    assert result[0]["kind"] == "inconnu"
    assert result[0]["requires_review"] is True


def test_empty_selection_has_no_fake_records():
    assert preview_documents([]) == []
