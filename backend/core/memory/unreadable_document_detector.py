"""
Detection des documents non lisibles.

Un document fait uniquement d'images (capture d'ecran collee
dans un Word, PDF scanne) ne contient aucun texte : ni pypdf ni
python-docx ne peuvent en tirer quoi que ce soit.

Plutot que d'extraire zero ligne en silence, NOVA le dit.

C'est la difference entre un logiciel qui ne trouve rien et un
logiciel qui explique pourquoi.
"""

import zipfile
from pathlib import Path
from typing import Any
from typing import Dict


class UnreadableDocumentDetector:

    IMAGE_EXTENSIONS = (
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".bmp",
        ".tif",
        ".tiff",
        ".webp",
        ".emf",
        ".wmf",
    )

    MIN_TEXT_CHARS = 30

    MIN_IMAGE_BYTES = 50000

    def inspect(
        self,
        path: Path,
        content: str = "",
    ) -> Dict[str, Any]:

        extension = path.suffix.lower()

        text_length = len(
            (content or "").strip()
        )

        result: Dict[str, Any] = {
            "name": path.name,
            "extension": extension,
            "text_characters": (
                text_length
            ),
            "embedded_images": 0,
            "image_bytes": 0,
            "readable": True,
            "reason": "",
            "advice": "",
        }

        if extension in (
            ".docx",
            ".pptx",
            ".xlsx",
        ):

            images, total = self._count_zip_media(
                path
            )

            result["embedded_images"] = images

            result["image_bytes"] = total

        if extension == ".pdf":

            result["embedded_images"] = (
                self._count_pdf_images(path)
            )

        result["readable"] = self._is_readable(
            result
        )

        if not result["readable"]:

            result["reason"] = (
                "Aucun texte lisible : "
                f"{result['embedded_images']} "
                "image(s) detectee(s), "
                f"{text_length} caractere(s) "
                "de texte."
            )

            result["advice"] = (
                "Fournissez le document "
                "d'origine (Excel, PDF texte "
                "ou CSV). NOVA ne devine "
                "jamais un prix a partir "
                "d'une image."
            )

        return result

    def _is_readable(
        self,
        info: Dict[str, Any],
    ) -> bool:

        if info["text_characters"] >= (
            self.MIN_TEXT_CHARS
        ):
            return True

        if (
            info["embedded_images"] >= 1
            and info["image_bytes"]
            >= self.MIN_IMAGE_BYTES
        ):
            return False

        return info["text_characters"] > 0

    def _count_zip_media(
        self,
        path: Path,
    ) -> tuple:

        images = 0

        total = 0

        try:

            with zipfile.ZipFile(
                str(path)
            ) as archive:

                for name in (
                    archive.namelist()
                ):

                    low = name.lower()

                    if "media/" not in low:
                        continue

                    if not low.endswith(
                        self.IMAGE_EXTENSIONS
                    ):
                        continue

                    images += 1

                    total += archive.getinfo(
                        name
                    ).file_size

        except Exception:

            return 0, 0

        return images, total

    def _count_pdf_images(
        self,
        path: Path,
    ) -> int:

        try:

            import pdfplumber

            with pdfplumber.open(
                str(path)
            ) as pdf:

                total = 0

                for page in pdf.pages[:10]:

                    total += len(page.images)

                return total

        except Exception:

            return 0
