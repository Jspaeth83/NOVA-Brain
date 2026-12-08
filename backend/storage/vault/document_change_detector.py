class DocumentChangeDetector:

    def is_new_document(
        self,
        document_hash: str,
        registry,
    ):

        return not registry.is_registered(
            document_hash
        )
