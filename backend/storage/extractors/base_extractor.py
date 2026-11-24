from abc import ABC
from abc import abstractmethod

from backend.storage.context.document_record import (
    DocumentRecord,
)


class BaseExtractor(
    ABC
):

    @abstractmethod
    def supports(
        self,
        record: DocumentRecord,
    ) -> bool:
        pass

    @abstractmethod
    def extract(
        self,
        record: DocumentRecord,
    ) -> str:
        pass