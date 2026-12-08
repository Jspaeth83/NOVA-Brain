import hashlib
from pathlib import Path


class DocumentMetadataExtractor:

    def build_metadata(
        self,
        file_path: str,
    ):

        file = Path(file_path)

        if not file.exists():

            raise FileNotFoundError(
                f"Fichier introuvable : "
                f"{file_path}"
            )

        return {
            "filename": file.name,
            "extension": file.suffix.lower(),
            "size": file.stat().st_size,
            "modified": file.stat().st_mtime,
            "hash": self._calculate_hash(
                file
            ),
        }

    def _calculate_hash(
        self,
        file_path: Path,
    ):

        sha256 = hashlib.sha256()

        with open(
            file_path,
            "rb",
        ) as file:

            while True:

                chunk = file.read(
                    4096
                )

                if not chunk:

                    break

                sha256.update(
                    chunk
                )

        return sha256.hexdigest()