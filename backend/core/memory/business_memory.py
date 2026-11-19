from datetime import datetime
from typing import Any, Dict, List


class BusinessMemory:
    """
    Mémoire métier centrale de NOVA Brain.

    Cette classe stocke les informations exploitées
    par les moteurs de décision, prévision et recommandation.
    """

    def __init__(self):
        self.clients: List[Dict[str, Any]] = []
        self.suppliers: List[Dict[str, Any]] = []
        self.products: List[Dict[str, Any]] = []
        self.visits: List[Dict[str, Any]] = []
        self.opportunities: List[Dict[str, Any]] = []

        self.created_at = datetime.now()

    def add_client(self, client: Dict[str, Any]) -> None:
        self.clients.append(client)

    def add_supplier(self, supplier: Dict[str, Any]) -> None:
        self.suppliers.append(supplier)

    def add_product(self, product: Dict[str, Any]) -> None:
        self.products.append(product)

    def add_visit(self, visit: Dict[str, Any]) -> None:
        self.visits.append(visit)

    def add_opportunity(self, opportunity: Dict[str, Any]) -> None:
        self.opportunities.append(opportunity)

    def get_summary(self) -> Dict[str, Any]:
        return {
            "clients": len(self.clients),
            "suppliers": len(self.suppliers),
            "products": len(self.products),
            "visits": len(self.visits),
            "opportunities": len(self.opportunities),
            "created_at": self.created_at.isoformat(),
        }


if __name__ == "__main__":

    memory = BusinessMemory()

    memory.add_client(
        {
            "name": "Client Test",
            "city": "Mulhouse",
        }
    )

    memory.add_supplier(
        {
            "name": "Supplier Test",
        }
    )

    memory.add_opportunity(
        {
            "title": "Développer le client",
            "potential": 5000,
        }
    )

    print()
    print("===== NOVA BRAIN MEMORY =====")
    print(memory.get_summary())
    print()