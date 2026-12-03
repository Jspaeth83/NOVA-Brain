"""
Referentiel de rapprochement des noms (clients et fournisseurs).

But : une seule entite pour plusieurs ecritures.

    GSA | GOUT ET SAVEURS D'AUJOURD'HUI -> GSA

Deux mecanismes :

1. les alias declares par l'utilisateur (colonne "Saisie / alias"
   vers colonne "Fournisseur standard" du classeur) ;
2. un rapprochement automatique par normalisation (casse, accents,
   ponctuation, espaces) puis distance d'edition, pour les fautes de
   frappe du type LECLERC SAINT LOUIS / LECLERC SAINTT LOUIS.

Choix du nom de reference, dans cet ordre :

    1. le libelle le plus frequent dans les documents ;
    2. a frequence egale, celui qui n'a pas de lettre doublee
       (SAINT est plus juste que SAINTT) ;
    3. a egalite encore, le plus court.

Le resultat ne depend donc jamais de l'ordre de lecture, et une
faute de frappe ne devient pas le nom officiel par accident.

Aucune fusion de lignes de vente : seuls les libelles sont
rapproches.
"""

import unicodedata
from typing import Any
from typing import Dict
from typing import List
from typing import Tuple


class EntityRegistry:

    AUTO_MERGE_RATIO = 0.92

    REVIEW_RATIO = 0.84

    def __init__(self):

        self.aliases: Dict[str, str] = {}

        self.canonical: Dict[str, str] = {}

        self.pending: List[Dict[str, Any]] = []

        self.counts: Dict[str, int] = {}

        self.reviewed: List[Dict[str, Any]] = []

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
                text[index]
                == text[index + 1]
                and text[index].isalpha()
            ):
                return True

        return False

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

        return 1 - distance / max(len(a), len(b))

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

            for j, rc in enumerate(right, 1):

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

    def _preferred(
        self,
        left: str,
        right: str,
    ) -> Tuple[str, str]:

        """
        Renvoie (reference, alias).

        1. le plus frequent ;
        2. puis celui sans lettre doublee ;
        3. puis le plus court.
        """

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

    def resolve_all(
        self,
        names: List[str],
        auto: bool = True,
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

        groups: Dict[str, List[str]] = {}

        for name in unique:

            key = self.normalize(name)

            if key in self.aliases:
                continue

            best = None

            best_ratio = 0.0

            for candidate in known:

                if (
                    self.normalize(candidate)
                    == key
                ):
                    continue

                ratio = self.similarity(
                    name,
                    candidate,
                )

                if ratio > best_ratio:

                    best = candidate

                    best_ratio = ratio

            if best is None:
                continue

            if best_ratio >= self.AUTO_MERGE_RATIO:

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

                groups.setdefault(
                    reference,
                    [],
                ).append(alias)

            elif best_ratio >= self.REVIEW_RATIO:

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

        self.reviewed = [
            {
                "reference": reference,
                "aliases": aliases,
            }
            for reference, aliases in (
                sorted(groups.items())
            )
            if aliases
        ]

        return mapping, self.pending
