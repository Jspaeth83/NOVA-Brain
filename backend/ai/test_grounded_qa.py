from backend.ai.grounded_qa import answer_with_evidence, collect_evidence


class FakeClient:
    def __init__(self, output):
        self.output = output
        self.calls = 0

    def generate(self, *args, **kwargs):
        self.calls += 1
        return self.output


def test_no_evidence_does_not_call_model():
    client = FakeClient('{}')
    result = answer_with_evidence('Que faire ?', {'recommendations': [{'title': 'Relancer', 'reason': 'x'}]}, client)
    assert result['status'] == 'insufficient_evidence'
    assert client.calls == 0


def test_unsupported_recommendation_is_dropped():
    client = FakeClient('{"answer":"À vérifier", "recommendations":[{"action":"Inventer un tarif", "why":"test", "evidence_ids":["E999"]}]}')
    analysis = {'recommendations': [{'title': 'Relancer client', 'source': 'document-123', 'reason': 'Baisse observée'}]}
    result = answer_with_evidence('Que faire ?', analysis, client)
    assert result['recommendations'] == []
    assert result['review_required'] is True


def test_valid_reference_is_preserved():
    client = FakeClient('{"answer":"À vérifier", "recommendations":[{"action":"Vérifier la baisse", "why":"Baisse observée", "evidence_ids":["E1"]}]}')
    analysis = {'recommendations': [{'title': 'Relancer client', 'source': 'document-123', 'reason': 'Baisse observée'}]}
    result = answer_with_evidence('Que faire ?', analysis, client)
    assert result['recommendations'][0]['evidence_ids'] == ['E1']
    assert result['sources'][0]['source'] == 'document-123'


def test_invalid_json_is_not_treated_as_valid():
    client = FakeClient('texte libre')
    analysis = {'recommendations': [{'title': 'Relancer client', 'source': 'document-123'}]}
    assert answer_with_evidence('Que faire ?', analysis, client)['status'] == 'invalid_model_output'
