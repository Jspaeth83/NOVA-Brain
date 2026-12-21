"""Market intelligence facade.

A count of products or suppliers is not market evidence. Until a
source-backed market analysis is available, return no signals or
risk score rather than manufacturing a conclusion.
"""


class MarketIntelligence:
    def get_market_signals(self):
        return []

    def get_opportunities(self):
        return []

    def analyze(self, memory) -> dict:
        return {
            "signals": [],
            "risks": [],
            "market_score": None,
            "status": "insufficient_evidence",
        }
