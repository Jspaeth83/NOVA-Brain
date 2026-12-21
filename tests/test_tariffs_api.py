from types import SimpleNamespace
from unittest.mock import patch

from backend.api.routes.offers import get_offers


def test_offers_use_shared_memory_and_filter_invalid_prices():
    memory = SimpleNamespace(products=[
        {"name": "Produit A", "supplier": "Maison A", "price": "12.50", "ean": "123"},
        {"name": "Produit B", "supplier": "Maison B", "price": "nan"},
        {"name": "Produit C", "supplier": "Maison C", "price": "-1"},
        {"name": "Produit D", "supplier": "Maison D", "price": None},
    ])
    with patch("backend.api.routes.offers.MemoryCache.memory", return_value=memory) as cached:
        result = get_offers()
    cached.assert_called_once_with()
    assert len(result) == 1
    assert result[0]["product"] == "Produit A"
    assert result[0]["price"] == 12.5
