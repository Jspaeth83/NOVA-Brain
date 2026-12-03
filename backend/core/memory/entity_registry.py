"""
Registre de rapprochement des noms.

Regime des LIEUX (clients, fournisseurs, maisons) :

    - normalisation (casse, accents, ponctuation) ;
    - puis distance d'edition, seuil 0.92 ;
    - le libelle le plus frequent fait reference, sinon celui
      sans lettre doublee, sinon le plus court.

Regime des PRODUITS :

    - garde-fou millesime + contenance : "Fleurie 2022 75cl" et
      "Fleurie 2023 75cl" ne fusionnent JAMAIS (deux produits,
      deux prix).
    - seuls les alias declares s'appliquent.

Ajout : correspondance d'un nom de DOSSIER contre les alias
declares. Un dossier "Go\u00fbts et Saveurs d'Aujourd'hui" doit
retrouver l'alias "GOUTS ET SAVEURS D'AUJOURD'HUI". C'est le
registre qui tranche, pas une liste codee en dur.
"""

import re
import unicodedata
from typing import Any
from typing import Dict
from typing import List
from typing import Tuple


class EntityRegistry:

    PLACE_MERGE_RATIO = 0.92

    REVIEW_RATIO = 0.84

    PRODUCT_MERGE_RATIO = 1.01

    #
    # Pour les noms de dossier : tolerance plus large, car un
    # dossier porte souvent des mots en plus. On reste prudent
    # malgre tout : 0.90.
    #

    FOLDER_RATIO = 0.90

    YEAR = re.compile(r"\b(19|20)\d{2}\b")

    VOLUME = re.compile(
        r"\b\d+(?:[.,]\d+)?\s*(cl|ml|l)\b",
        re.IGNORECASE,
    )

    def __init__(self):

        self.aliases: Dict[str, str] = {}

        self.canonical: Dict[str, str] = {}

        self.pending: List[Dict[str, Any]] = []

        self.counts: Dict[str, int] = {}

        self.merged: List[Dict[str, Any]] = []

        self.blocked: List[Dict[str, Any]] = []

    #
    # --------------------------------------------------
    # Frequences

    def add_counts(self, counts: Dict[str, int]) -> None:

        for name, count in (counts or {}).items():

            if not name:
                continue

            self.counts[name] = (
                self.counts.get(name, 0)
                + int(count)
            )

    def frequency(self, name: str) -> int:

        return self.counts.get(name, 0)

    #
    # --------------------------------------------------
    # Alias declares

    def declare_alias(
        self,
        alias: str,
        canonical: str,
    ) -> None:

        key = self.normalize(alias)

        name = (canonical or "").strip()

        if not key or not name:
            return

        if self.normalize(name) == key:
            return

        self.aliases[key] = name

        self.canonical[name] = name

    def load_alias_table(
        self,
        rows,
        alias_key,
        canonical_key,
    ) -> int:

        declared = 0

        for row in rows or []:

            alias = str(
                row.get(alias_key, "") or ""
            ).strip()

            canonical = str(
                row.get(
                    canonical_key,
                    "",
                )
                or ""
            ).strip()

            if not alias or not canonical:
                continue

            if alias == canonical:
                continue

            before = len(self.aliases)

            self.declare_alias(alias, canonical)

            if len(self.aliases) > before:
                declared += 1

        return declared

    #
    # --------------------------------------------------
    # Normalisation

    def normalize(
        self,
        value: Any,
    ) -> str:

        if value is None:
            return ""

        text = str(value).strip().upper()

        text = unicodedata.normalize(
            "NFKD",
            text,
        )

        text = "".join(
            c for c in text
            if not unicodedata.combining(c)
        )

        parts: List[str] = []

        previous = False

        for c in text:

            if c.isalnum():

                parts.append(c)

                previous = False

                continue

            if not previous:

                parts.append(" ")

                previous = True

        return "".join(parts).strip()

    def _has_double_letter(
        self,
        name: str,
    ) -> bool:

        text = self.normalize(name)

        for index in range(
            len(text) - 1
        ):

            if (
                text[index] == text[index + 1]
                and text[index].isalpha()
            ):
                return True

        return False

    #
    # --------------------------------------------------
    # Produits : garde-fou

    def product_signature(
        self,
        name: str,
    ) -> Tuple[str, str]:

        text = self.normalize(name)

        year = self.YEAR.search(text)

        volume = self.VOLUME.search(text)

        return (
            year.group(0) if year else "",
            volume.group(0) if volume else "",
        )

    def product_conflict(
        self,
        left: str,
        right: str,
    ) -> bool:

        return (
            self.product_signature(left)
            != self.product_signature(right)
        )

    #
    # --------------------------------------------------
    # Similarite

    def similarity(
        self,
        left: str,
        right: str,
    ) -> float:

        a = self.normalize(left)

        b = self.normalize(right)

        if not a or not b:
            return 0.0

        if a == b:
            return 1.0

        distance = self._levenshtein(a, b)

        return 1 - distance / max(
            len(a),
            len(b),
        )

    def _levenshtein(
        self,
        left: str,
        right: str,
    ) -> int:

        if left == right:
            return 0

        if not left:
            return len(right)

        if not right:
            return len(left)

        previous = list(
            range(len(right) + 1)
        )

        for i, lc in enumerate(left, 1):

            current = [i]

            for j, rc in enumerate(
                right,
                1,
            ):

                cost = 0 if lc == rc else 1

                current.append(
                    min(
                        current[j - 1] + 1,
                        previous[j] + 1,
                        previous[j - 1] + cost,
                    )
                )

            previous = current

        return previous[-1]

    #
    # --------------------------------------------------
    # Resolution

    def resolve(
        self,
        value: Any,
    ) -> str:

        name = str(value or "").strip()

        if not name:
            return ""

        key = self.normalize(name)

        if key in self.aliases:
            return self.aliases[key]

        return name

    #
    # --------------------------------------------------
    # Dossier -> fournisseur

    def resolve_folder(
        self,
        folder: str,
    ) -> str:

        """
        Confronte un nom de dossier aux alias declares.

        1. correspondance exacte apres normalisation ;
        2. inclusion : l'alias est contenu dans le dossier ;
        3. similarite elevee (0.90) ;
        4. pour les alias de 4 lettres et plus seulement, afin
           d'eviter qu'une abreviation ne capte un dossier.
        """

        name = str(folder or "").strip()

        if not name:
            return ""

        key = self.normalize(name)

        if not key:
            return ""

        if key in self.aliases:

            return self.aliases[key]

        if key in self.canonical:

            return self.canonical[key]

        #
        # Inclusion, du plus long au plus court
        #

        for candidate in sorted(
            self.aliases,
            key=len,
            reverse=True,
        ):

            if len(candidate) < 4:
                continue

            if candidate in key:

                return self.aliases[
                    candidate
                ]

        #
        # Similarite
        #

        best = ""

        best_ratio = 0.0

        for candidate in sorted(
            self.aliases,
            key=len,
            reverse=True,
        ):

            if len(candidate) < 4:
                continue

            ratio = self.similarity(
                key,
                candidate,
            )

            if ratio > best_ratio:

                best = self.aliases[
                    candidate
                ]

                best_ratio = ratio

        if best_ratio >= self.FOLDER_RATIO:

            return best

        return ""

    def _preferred(
        self,
        left: str,
        right: str,
    ) -> Tuple[str, str]:

        left_count = self.frequency(left)

        right_count = self.frequency(right)

        if left_count != right_count:

            if left_count > right_count:
                return left, right

            return right, left

        left_double = self._has_double_letter(
            left
        )

        right_double = self._has_double_letter(
            right
        )

        if left_double != right_double:

            if not left_double:
                return left, right

            return right, left

        if len(left) <= len(right):
            return left, right

        return right, left

    #
    # --------------------------------------------------
    # Rapprochement : lieux

    def resolve_places(
        self,
        names: List[str],
        auto: bool = True,
    ):

        return self._resolve(
            names,
            auto,
            guard=False,
            ratio=self.PLACE_MERGE_RATIO,
        )

    #
    # --------------------------------------------------
    # Rapprochement : produits

    def resolve_products(
        self,
        names: List[str],
        auto: bool = True,
    ):

        return self._resolve(
            names,
            auto,
            guard=True,
            ratio=self.PRODUCT_MERGE_RATIO,
        )

    def resolve_all(
        self,
        names: List[str],
        auto: bool = True,
    ):

        return self.resolve_places(
            names,
            auto,
        )

    def _resolve(
        self,
        names: List[str],
        auto: bool,
        guard: bool,
        ratio: float,
    ):

        unique: List[str] = []

        seen = set()

        for name in names:

            if not name:
                continue

            key = self.normalize(name)

            if key in seen:
                continue

            seen.add(key)

            unique.append(name)

        mapping: Dict[str, str] = {}

        known: List[str] = []

        for name in unique:

            resolved = self.resolve(name)

            mapping[name] = resolved

            if resolved not in known:
                known.append(resolved)

        if not auto:

            return mapping, []

        for name in unique:

            key = self.normalize(name)

            if key in self.aliases:
                continue

            best = None

            best_ratio = 0.0

            blocked = None

            for candidate in known:

                if self.normalize(candidate) == key:
                    continue

                if (
                    guard
                    and self.product_conflict(
                        name,
                        candidate,
                    )
                ):

                    if blocked is None:
                        blocked = candidate

                    continue

                value = self.similarity(
                    name,
                    candidate,
                )

                if value > best_ratio:

                    best = candidate

                    best_ratio = value

            if (
                best is not None
                and best_ratio >= ratio
            ):

                reference, alias = self._preferred(
                    name,
                    best,
                )

                self.declare_alias(
                    alias,
                    reference,
                )

                mapping[name] = reference

                mapping[alias] = reference

                if reference not in known:
                    known.append(reference)

                self.merged.append(
                    {
                        "alias": alias,
                        "canonical": reference,
                        "ratio": round(
                            best_ratio,
                            3,
                        ),
                        "family": (
                            "produit"
                            if guard
                            else "lieu"
                        ),
                    }
                )

            elif (
                best is not None
                and best_ratio >= self.REVIEW_RATIO
            ):

                self.pending.append(
                    {
                        "alias": name,
                        "canonical": best,
                        "ratio": round(
                            best_ratio,
                            3,
                        ),
                    }
                )

            elif blocked is not None:

                self.blocked.append(
                    {
                        "alias": name,
                        "canonical": blocked,
                        "ratio": round(
                            self.similarity(
                                name,
                                blocked,
                            ),
                            3,
                        ),
                        "reason": (
                            "millesime ou contenance "
                            "differents"
                        ),
                    }
                )

        return mapping, self.pending
