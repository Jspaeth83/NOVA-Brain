class HomeStartupStateBuilder:

    def build(
        self,
        memory,
    ):

        has_clients = (
            len(memory.clients) > 0
        )

        has_suppliers = (
            len(memory.suppliers) > 0
        )

        has_products = (
            len(memory.products) > 0
        )

        has_invoices = (
            len(memory.invoices) > 0
        )

        is_empty = not any(
            [
                has_clients,
                has_suppliers,
                has_products,
                has_invoices,
            ]
        )

        if is_empty:

            return {

                "mode": "startup",

                "title": (
                    "Bienvenue dans NOVA Brain"
                ),

                "message": (
                    "Commencez par importer "
                    "vos premiers documents."
                ),

                "next_steps": [

                    "Importer un tarif",

                    "Importer une facture",

                    "Importer un contrat",

                    "Importer un dossier fournisseur",

                ],

            }

        return {

            "mode": "operational",

            "title": (
                "NOVA opérationnel"
            ),

            "message": (
                "Les données métier "
                "sont disponibles."
            ),

            "next_steps": [],

        }