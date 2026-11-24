from dataclasses import asdict
from dataclasses import dataclass

from backend.storage.context.document_record import (
    DocumentRecord,
)


@dataclass
class ExtractedDocument:

    record: DocumentRecord

    content: str

    character_count: int = 0

    word_count: int = 0

    extraction_success: bool = True

    extraction_error: str | None = None

    def __post_init__(
        self,
    ):

        if self.content:

            self.character_count = (
                len(self.content)
            )

            self.word_count = (
                len(
                    self.content.split()
                )
            )

    def to_dict(
        self,
    ):

        return asdict(
            self
        )