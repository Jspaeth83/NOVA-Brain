class SupplierWebIntelligence:

    def get_suppliers(self):

        return [
            {
                "name":
                "Sir Chill Gin",
                "website":
                "",
            },
            {
                "name":
                "DrinkSafe",
                "website":
                "",
            },
            {
                "name":
                "Ouche Nanon",
                "website":
                "",
            },
            {
                "name":
                "La Grange des Copains",
                "website":
                "",
            },
            {
                "name":
                "Barateau & Lafon",
                "website":
                "",
            },
        ]

    def build_signals(self):

        signals = []

        for supplier in (
            self.get_suppliers()
        ):

            signals.append(
                {
                    "supplier":
                    supplier["name"],
                    "website":
                    supplier["website"],
                    "category":
                    "unknown",
                    "signal":
                    "to_be_discovered",
                }
            )

        return signals
