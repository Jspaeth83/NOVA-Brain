"""Classify business documents before extraction into commercial memory.

User-confirmed categories are preferred only while the imported file's SHA-256
matches its recorded hash. A category is not proof of revenue or commission.
"""
import re
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional


class DocumentKindClassifier:
    VENTES = "ventes"
    TARIF = "tarif"
    DEVIS = "devis"
    COMMANDE = "commande"
    LIVRAISON = "livraison"
    PROFORMA = "proforma"
    FACTURE = "facture"
    INCONNU = "inconnu"
    COMMERCIALES = (VENTES,)
    SUIVI = (DEVIS, COMMANDE, LIVRAISON, PROFORMA, FACTURE)
    MAX_PARENTS = 3
    FOLDERS: Dict[str, str] = {
        "tarifs": TARIF, "tarif": TARIF, "pricing": TARIF, "prix": TARIF,
        "grille tarifaire": TARIF, "bl": LIVRAISON, "bl signes": LIVRAISON,
        "bl signe": LIVRAISON, "bon de livraison": LIVRAISON,
        "bons de livraison": LIVRAISON, "livraison": LIVRAISON,
        "livraisons": LIVRAISON, "commande": COMMANDE, "commandes": COMMANDE,
        "devis": DEVIS, "offre": DEVIS, "offres": DEVIS,
        "offres de prix": DEVIS, "quote": DEVIS, "quotes": DEVIS,
        "bon de commande": COMMANDE, "bons de commande": COMMANDE,
        "proforma": PROFORMA, "pro forma": PROFORMA,
        "factures pro forma": PROFORMA, "facture": FACTURE,
        "factures": FACTURE, "facturation": FACTURE,
        "factures definitives": FACTURE, "ventes": VENTES,
        "vente": VENTES, "sales": VENTES,
        "chiffre d'affaires": VENTES, "commissions": VENTES,
    }
    CONTENT: Dict[str, str] = {
        "devis": "devis|offre de prix|offre commerciale|proposition commerciale|quotation|quote",
        "proforma": "facture pro forma|facture proforma|pro forma|proforma",
        "commande": "bon de commande|numero de commande|n° de commande|commande n|notre commande|votre commande",
        "livraison": "bon de livraison|bordereau de livraison|bl n|n° de bl|date de livraison|livre conforme|recu le|colis",
        "facture": "facture n|n° de facture|total ttc|montant ttc|echeance|a payer|reglement|virement",
        "tarif": "tarif|prix unitaire|prix public|condition tarifaire|grille de prix|prix conseille|conditions de vente",
    }
    NAME_PATTERNS: Dict[str, str] = {
        "proforma": r"pro[\s_-]?forma|\bpf[\s_-]?\d",
        "devis": r"\bdevis\b|\bquote\b|offre[\s_-]?(?:de[\s_-]?)?prix",
        "commande": r"\bbc[\s_-]?\d|bon[\s_-]?de[\s_-]?commande|\bcmd[\s_-]?\d",
        "livraison": r"\bbl[\s_-]?\d|bon[\s_-]?de[\s_-]?livraison|bordereau",
        "facture": r"\bfac[\s_-]?\d|facture|invoice|\bft[\s_-]?\d",
        "tarif": r"tarif|price[\s_-]?list|grille",
    }

    def _plain(self, text: str) -> str:
        raw = str(text or "").strip().lower()
        decomposed = unicodedata.normalize("NFKD", raw)
        stripped = "".join(c for c in decomposed if not unicodedata.combining(c))
        return re.sub(r"\s+", " ", stripped).strip()

    def _known(self, name: str) -> Optional[str]:
        return self.FOLDERS.get(self._plain(name))

    def _from_folder(self, path: Path, roots: Optional[List[Path]] = None) -> Optional[str]:
        allowed = []
        for root in roots or []:
            try:
                allowed.append(root.resolve())
            except OSError:
                continue
        for depth, parent in enumerate(path.parents):
            if depth >= self.MAX_PARENTS:
                break
            if allowed:
                try:
                    resolved = parent.resolve()
                except OSError:
                    continue
                if not any(resolved == root or root in resolved.parents for root in allowed):
                    break
            found = self._known(parent.name)
            if found:
                return found
        return None

    def _from_name(self, path: Path) -> Optional[str]:
        stem = self._plain(path.stem)
        for kind, pattern in self.NAME_PATTERNS.items():
            try:
                if re.search(pattern, stem):
                    return kind
            except re.error:
                continue
        return None

    def _from_content(self, content: str) -> Optional[str]:
        haystack = self._plain(content)[:20000]
        if not haystack:
            return None
        scores = {}
        for kind, expression in self.CONTENT.items():
            total = sum(len(re.findall(re.escape(token.strip()), haystack)) for token in expression.split("|") if token.strip())
            if total:
                scores[kind] = total
        if not scores:
            return None
        best = max(scores.values())
        winners = [kind for kind, value in scores.items() if value == best]
        return winners[0] if len(winners) == 1 else None

    def _confirmed(self, path: Path) -> Optional[str]:
        try:
            from backend.core.storage.workspace import Workspace
            from backend.core.memory.import_decisions import confirmed_kind
            return confirmed_kind(Workspace.current(), path)
        except (OSError, ValueError, TypeError):
            return None

    def classify(self, path: Path, content: str = "", sheet_kind: str = "",
                 roles: Optional[List[str]] = None,
                 roots: Optional[List[Path]] = None) -> Dict[str, Any]:
        path = Path(path)
        confirmed = self._confirmed(path)
        if confirmed:
            return self._decision(confirmed, "user_confirmed")
        folder = self._from_folder(path, roots)
        declared = self._known(sheet_kind) if sheet_kind else None
        name = self._from_name(path)
        for candidate, origin in ((folder, "dossier"), (declared, "feuille"), (name, "fichier")):
            if candidate:
                return self._decision(candidate, origin)
        content_kind = self._from_content(content)
        if content_kind == self.FACTURE and roles and {"revenue", "commission"}.intersection(roles):
            normalized = self._plain(content)
            markers = ("facture n", "n° de facture", "n de facture", "total ttc", "montant ttc", "a payer")
            if not any(marker in normalized for marker in markers):
                content_kind = None
        if content_kind:
            return self._decision(content_kind, "contenu")
        if roles and {"revenue", "commission"}.intersection(roles):
            return self._decision(self.VENTES, "colonnes")
        return self._decision(self.INCONNU, "aucun")

    def _decision(self, kind: str, source: str) -> Dict[str, Any]:
        return {"kind": kind, "source": source,
                "commercial": kind in self.COMMERCIALES,
                "tracked": kind in self.SUIVI}
