class DocumentEntityRegistry:

    def __init__(self):

        self.clients = set()
        self.suppliers = set()
        self.products = set()
        self.contracts = set()
        self.orders = set()
        self.invoices = set()
        self.territories = set()

    def add_entities(self, entities: dict):

        self.clients.update(
            entities.get("clients", [])
        )

        self.suppliers.update(
            entities.get("suppliers", [])
        )

        self.products.update(
            entities.get("products", [])
        )

        self.contracts.update(
            entities.get("contracts", [])
        )

        self.orders.update(
            entities.get("orders", [])
        )

        self.invoices.update(
            entities.get("invoices", [])
        )

        self.territories.update(
            entities.get("territories", [])
        )

    def summary(self):

        return {
            "clients": len(self.clients),
            "suppliers": len(self.suppliers),
            "products": len(self.products),
            "contracts": len(self.contracts),
            "orders": len(self.orders),
            "invoices": len(self.invoices),
            "territories": len(self.territories),
        }