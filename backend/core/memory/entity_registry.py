"""
Referentiel de rapprochement des noms.

DEUX REGIMES, et deux methodes SEPAREES, parce qu'un meme seuil
ne peut pas servir aux deux cas :

    resolve_places()   -> clients, fournisseurs, maisons
        Un lieu ne se distingue jamais par un millesime ni une
        contenance. "CAVE D'AZE" et "Cave d'Azé" sont la meme
        maison : similarite 1.0 apres normalisation, fusion sure.
        Seuil : 0.92.

    resolve_products() -> produits
        "Fleurie 2022 rouge 75cl" et "Fleurie 2023 rouge 75cl"
        ont une similarite de 0.96 mais sont DEUX produits :
        deux millesimes, deux prix. Idem 37,5cl contre 75cl.
        Le garde-fou millesime + contenance interdit la fusion.

Melanger les deux provoquait un comportement dependant de
l'ordre des appels. Chaque famille a donc sa methode.

Regle de choix du nom de reference :
    1. le libelle le plus frequent ;
    2. puis celui sans lettre doublee (SAINT plutot que SAINTT) ;
    3. puis le plus court.

Aucune fusion de lignes de vente : seuls les libelles sont
rapproches.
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

    #
    # Au-dessus de 1.0 : aucune fusion automatique de produits.
    # Seuls les alias declares par l'utilisateur s'appliquent.
    #

    PRODUCT_MERGE_RATIO = 1.01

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

    def add_counts(
        self,
        counts: Dict[str, int],
    ) -> None:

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
    # Resolution simple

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
    # Rapprochement : lieux (clients, fournisseurs, maisons)

    def resolve_places(
        self,
        names: List[str],
        auto: bool = True,
    ) -> Tuple[
        Dict[str, str],
        List[Dict[str, Any]],
    ]:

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
    ) -> Tuple[
        Dict[str, str],
        List[Dict[str, Any]],
    ]:

        return self._resolve(
            names,
            auto,
            guard=True,
            ratio=self.PRODUCT_MERGE_RATIO,
        )

    #
    # Compatibilite : ancien nom, regime des lieux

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
    ) -> Tuple[
        Dict[str, str],
        List[Dict[str, Any]],
    ]:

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
                            "millesime ou "
                            "contenance differents"
                        ),
                    }
                )

        return mapping, self.pending
