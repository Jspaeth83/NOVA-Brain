from backend.ai.grounded_qa import collect_evidence, answer_with_evidence


def test_cross_module_evidence_is_selected_by_question():
    analysis = {
        "supplier_signals": [{"title": "Contrat", "source": "doc-f", "reason": "Contrat fournisseur"}],
        "budget_signals": [{"title": "Objectif budget", "source": "doc-b", "reason": "Objectif budget annuel"}],
    }
    result = collect_evidence(analysis, "Quel objectif budget ?")
    assert result[0]["source"] == "doc-b"
    assert len(result) == 2


def test_records_without_sources_are_excluded():
    assert collect_evidence({"budget_signals": [{"title": "Objectif", "value": 100}]}) == []


def test_no_evidence_never_calls_ollama():
    class Client:
        def generate(self, *args, **kwargs):
            raise AssertionError("Ollama must not be called")
    assert answer_with_evidence("Budget ?", {"budget_signals": [{"title": "Objectif"}]}, Client())["status"] == "insufficient_evidence"
