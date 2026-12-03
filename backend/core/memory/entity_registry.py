"""
Referentiel de rapprochement des noms (clients et fournisseurs).

But : une seule entite pour plusieurs ecritures.

    GSA | GOUT ET SAVEURS D'AUJO | GOUTS ET SAVEURS D'AUJ
    -> GSA

Deux mecanismes :

1. les alias declares par l'utilisateur (colonne "Saisie / alias"
   vers colonne "Fournisseur standard" du classeur) ;
2. une normalisation automatique (casse, accents, ponctuation)
   completee par une distance d'edition pour les fautes de frappe.

Le referentiel n'invente jamais un rapprochement : au doute, il
conserve les deux libelles et signale la paire a valider.
"""

import unicodedata
from typing import Any
from typing import Dict
from typing import List
from typing import Tuple


class EntityRegistry:

    AUTO_MERGE_RATIO = 0.94

    REVIEW_RATIO = 0.86

    def __init__(self):

        self.aliases: Dict[str, str] = {}

        self.canonical: Dict[str, str] = {}

        self.pending: List[Dict[str, Any]] = []

    def declare_alias(self, alias, canonical):

        key = self.normalize(alias)

        name = (canonical or "").strip()

        if not key or not name:
            return

        self.aliases[key] = name

        self.canonical[name] = name

    def load_alias_table(self, rows, alias_key, canonical_key):

        declared = 0

        for row in rows or []:

            alias = str(row.get(alias_key, "") or "").strip()

            canonical = str(row.get(canonical_key, "") or "").strip()

            if not alias or not canonical:
                continue

            if alias == canonical:
                continue

            self.declare_alias(alias, canonical)

            declared += 1

        return declared

    def normalize(self, value):

        if value is None:
            return ""

        text = str(value).strip().upper()

        text = unicodedata.normalize("NFKD", text)

        text = "".join(
            c for c in text if not unicodedata.combining(c)
        )

        parts = []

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

    def similarity(self, left, right):

        a = self.normalize(left)

        b = self.normalize(right)

        if not a or not b:
            return 0.0

        if a == b:
            return 1.0

        distance = self._levenshtein(a, b)

        return 1 - distance / max(len(a), len(b))

    def _levenshtein(self, left, right):

        if left == right:
            return 0

        if not left:
            return len(right)

        if not right:
            return len(left)

        previous = list(range(len(right) + 1))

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

    def resolve(self, value):

        name = str(value or "").strip()

        if not name:
            return ""

        key = self.normalize(name)

        if key in self.aliases:
            return self.aliases[key]

        return name

    def resolve_all(self, names, auto=True):

        unique = []

        seen = set()

        for name in names:

            if not name:
                continue

            key = self.normalize(name)

            if key in seen:
                continue

            seen.add(key)

            unique.append(name)

        mapping = {}

        known = []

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

            for candidate in known:

                if self.normalize(candidate) == key:
                    continue

                ratio = self.similarity(name, candidate)

                if ratio > best_ratio:

                    best = candidate

                    best_ratio = ratio

            if best is None:
                continue

            if best_ratio >= self.AUTO_MERGE_RATIO:

                mapping[name] = best

                self.declare_alias(name, best)

            elif best_ratio >= self.REVIEW_RATIO:

                self.pending.append(
                    {
                        "alias": name,
                        "canonical": best,
                        "ratio": round(best_ratio, 3),
                    }
                )

        return mapping, self.pending
