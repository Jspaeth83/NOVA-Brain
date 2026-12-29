from types import SimpleNamespace
from backend.ai.business_context import enrich_analysis


def test_sourced_products_are_connected_without_invention():
    memory = SimpleNamespace(products=[{"name": "Produit réel", "source_document": "tarif.pdf", "price": 12}], clients=[{"name": "Client sans source"}])
    result = enrich_analysis({}, memory)
    assert result["product_signals"][0]["source"] == "tarif.pdf"
    assert result["product_signals"][0]["price"] == 12
    assert "customer_signals" not in result


def test_empty_memory_does_not_generate_fake_data():
    assert enrich_analysis({}, SimpleNamespace()) == {}


def test_existing_analysis_is_preserved():
    memory = SimpleNamespace(products=[])
    analysis = {"recommendations": [{"title": "Analyse existante"}]}
    assert enrich_analysis(analysis, memory) == analysis
