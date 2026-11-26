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
                    "Aucune donnée métier n'a encore "
                    "été identifiée."
                ),

                "assistant_message": (
                    "Commencez par importer un premier "
                    "dossier métier. NOVA analysera "
                    "automatiquement les documents "
                    "qu'il contient et construira sa "
                    "mémoire commerciale."
                ),

                "steps": [

                    {
                        "step": 1,
                        "title": (
                            "Importer un dossier métier"
                        ),
                    },

                    {
                        "step": 2,
                        "title": (
                            "Analyser les documents"
                        ),
                    },

                    {
                        "step": 3,
                        "title": (
                            "Construire la mémoire métier"
                        ),
                    },

                    {
                        "step": 4,
                        "title": (
                            "Lancer la première analyse"
                        ),
                    },

                ],

            }

        return {

            "mode": "operational",

            "title": (
                "NOVA opérationnel"
            ),

            "message": (
                "Les données métier sont "
                "disponibles."
            ),

            "assistant_message": (
                "NOVA poursuit l'analyse de votre "
                "activité commerciale."
            ),

            "steps": [],

        }