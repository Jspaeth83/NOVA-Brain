from backend.core.brain.decision_engine import DecisionEngine


def test_no_input_means_no_recommendations():
    assert DecisionEngine().analyze([]) == []


def test_incomplete_or_invalid_opportunities_are_not_invented():
    assert DecisionEngine().analyze([
        {"title": "Exemple", "action": "Appeler"},
        {"title": "Exemple", "action": "Appeler", "reason": "Source", "potential": "nan"},
    ]) == []


def test_valid_supplied_opportunity_is_retained():
    result = DecisionEngine().analyze([{
        "title": "Action documentée", "action": "Vérifier", "reason": "Donnée importée",
        "priority": 1, "potential": 0,
    }])
    assert len(result) == 1
    assert result[0].title == "Action documentée"
