from backend.core.memory.document_classification_result import (
    DocumentClassificationResult,
)


class DocumentClassificationRegistry:

    def __init__(self):

        self.results: list[
            DocumentClassificationResult
        ] = []

    def add(
        self,
        result: DocumentClassificationResult,
    ):

        self.results.append(
            result
        )

    def get_by_type(
        self,
        document_type: str,
    ):

        return [
            result
            for result in self.results
            if (
                result.document_type
                == document_type
            )
        ]

    def total_count(
        self,
    ):

        return len(
            self.results
        )

    def summary(
        self,
    ):

        summary = {}

        for result in self.results:

            summary[
                result.document_type
            ] = summary.get(
                result.document_type,
                0,
            ) + 1

        return summary