"""
Reconstruction de tableaux a partir de texte brut.

Le texte d'un PDF ou d'un Word arrive en lignes. Un tableau y
apparait comme une suite de valeurs alignees a l'interieur d'une
meme ligne, ou comme des lignes regulieres.

Ce module detecte la structure sans rien connaitre du document :

    - il decoupe chaque ligne sur les separateurs visibles
      (espaces multiples, tabulations, barres, points-virgules) ;
    - il retient la largeur de ligne la plus frequente comme
      nombre de colonnes du tableau ;
    - il rend une matrice prete pour TableExtractionEngine.

Aucune donnee n'est inventee : si rien de tabulaire n'est
reconnu, la liste renvoyee est vide.
"""

import re
from typing import Any
from typing import List


class TextTableBuilder:

    MIN_ROWS = 2

    MIN_COLUMNS = 2

    SEPARATORS = (
        r"\t+",
        r"\s{2,}",
        r"\s*[|]\s*",
        r"\s*;\s*",
    )

    def _split(self, line: str) -> List[str]:

        for pattern in self.SEPARATORS:

            parts = re.split(pattern, line)

            parts = [
                p.strip()
                for p in parts
                if p.strip()
            ]

            if len(parts) >= self.MIN_COLUMNS:
                return parts

        return []

    def build(
        self,
        text: str,
        max_lines: int = 4000,
    ) -> List[List[Any]]:

        if not text:
            return []

        lines = [
            line.rstrip()
            for line in text.splitlines()
        ]

        if len(lines) > max_lines:
            lines = lines[:max_lines]

        rows: List[List[str]] = []

        for line in lines:

            if not line.strip():
                continue

            parts = self._split(line)

            if len(parts) >= self.MIN_COLUMNS:
                rows.append(parts)

        if len(rows) < self.MIN_ROWS:
            return []

        #
        # Largeur dominante = nombre de colonnes du tableau.
        #

        widths = {}

        for row in rows:

            width = len(row)

            widths[width] = (
                widths.get(width, 0) + 1
            )

        dominant = max(
            widths.items(),
            key=lambda item: (
                item[1],
                item[0],
            ),
        )[0]

        if dominant < self.MIN_COLUMNS:
            return []

        kept = [
            row
            for row in rows
            if len(row) == dominant
        ]

        if len(kept) < self.MIN_ROWS:
            return []

        return kept

    def candidate_blocks(
        self,
        text: str,
    ) -> List[List[List[Any]]]:

        """
        Renvoie plusieurs matrices candidates :
        le tableau complet, puis les blocs separes par une ligne
        vide, pour couvrir les documents a plusieurs tableaux.
        """

        blocks: List[List[List[Any]]] = []

        whole = self.build(text)

        if whole:
            blocks.append(whole)

        current: List[str] = []

        for line in (text or "").splitlines():

            if line.strip():

                current.append(line)

                continue

            if len(current) >= self.MIN_ROWS:

                chunk = self.build(
                    "\n".join(current)
                )

                if chunk:
                    blocks.append(chunk)

            current = []

        if len(current) >= self.MIN_ROWS:

            chunk = self.build(
                "\n".join(current)
            )

            if chunk:
                blocks.append(chunk)

        return blocks
