from datetime import datetime


class SupplierKnowledgeBuilder:

    def build(
        self,
        profile: dict,
        registry_documents: dict,
    ):

        return {
            "supplier": profile[
                "supplier"
            ],
            "status": "active",
            "last_scan": datetime.now().isoformat(),
            "documents_count": profile[
                "documents_count"
            ],
            "catalogues": profile[
                "catalogues"
            ],
            "pricing_files": profile[
                "pricing_files"
            ],
            "contracts": profile[
                "contracts"
            ],
            "promotions": profile[
                "promotions"
            ],
            "presentations": profile[
                "presentations"
            ],
            "emails": profile[
                "emails"
            ],
            "unknown": profile[
                "unknown"
            ],
            "known_documents": [
                doc["filename"]
                for doc in registry_documents.values()
            ],
        }
