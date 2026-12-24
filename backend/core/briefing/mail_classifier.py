"""Classification of imported mail using user rules and evidence-based business signals.

The classifier never claims an order is unprocessed merely because it was mentioned.
"""
import re
import unicodedata
from email.utils import parseaddr
from typing import Any, Dict, List
from backend.core.storage.workspace import Workspace


class MailClassifier:
    CONFIG_NAME = "mail.json"
    DEFAULT_URGENT = (
        "urgent", "urgence", "des maintenant", "au plus vite", "avant ce soir",
        "relance", "impaye", "echeance", "deadline", "rupture", "penurie",
        "erreur", "probleme", "annulation", "annule", "report", "confirmer",
        "validation", "signature", "facture",
    )
    ORDER = re.compile(r"\b(?:commande|bon de commande|purchase order|nouvelle commande)\b")
    CONFIRMED = re.compile(r"\b(?:confirmation de commande|commande confirmee|commande validee|commande traitee|commande expediee|commande livree|order confirmed|order shipped)\b")
    CLAIM = re.compile(r"\b(?:reclamation|litige|livraison en retard|colis perdu|produit endommage|non livre|rupture de stock)\b")
    REQUEST = re.compile(r"\b(?:demande de devis|demande de tarif|demande de prix|quotation request|price request)\b")

    def __init__(self):
        self.workspace = Workspace.current()
        self.config = self._load()

    def _load(self) -> Dict[str, Any]:
        default = {
            "domains_pro": [], "domains_perso": [], "known_pro": [],
            "known_perso": [], "urgent_words": list(self.DEFAULT_URGENT),
        }
        stored = self.workspace.read_config(self.CONFIG_NAME, default={}) or {}
        for key in default:
            if isinstance(stored.get(key), list):
                default[key] = [str(v).strip().lower() for v in stored[key] if str(v).strip()]
        return default

    def save(self, payload: Dict[str, Any]) -> bool:
        saved = self.workspace.write_config(self.CONFIG_NAME, {
            key: payload.get(key, []) for key in (
                "domains_pro", "domains_perso", "known_pro", "known_perso", "urgent_words"
            )
        })
        if saved:
            self.config = self._load()
        return saved

    def _normalize(self, text: Any) -> str:
        value = unicodedata.normalize("NFKD", str(text or "").casefold())
        return "".join(c for c in value if not unicodedata.combining(c))

    def _domain(self, address: str) -> str:
        mail = parseaddr(str(address or ""))[1].lower()
        return mail.rsplit("@", 1)[-1] if "@" in mail else ""

    def classify(self, address: str) -> str:
        mail = parseaddr(str(address or ""))[1].lower()
        if not mail:
            return "inconnu"
        pro = set(self.config.get("known_pro", []))
        perso = set(self.config.get("known_perso", []))
        if mail in pro and mail in perso:
            return "inconnu"
        if mail in pro:
            return "pro"
        if mail in perso:
            return "perso"
        domain = self._domain(mail)
        def matches(key: str) -> bool:
            return any(domain == candidate or domain.endswith("." + candidate)
                       for candidate in self.config.get(key, []) if candidate)
        is_pro, is_perso = matches("domains_pro"), matches("domains_perso")
        if is_pro == is_perso:
            return "inconnu"
        return "pro" if is_pro else "perso"

    def is_urgent(self, subject: str, body: str = "") -> bool:
        text = self._normalize(f"{subject or ''} {body or ''}")
        return any(re.search(r"(?<!\w)" + re.escape(self._normalize(word)) + r"(?!\w)", text)
                   for word in self.config.get("urgent_words", []) if word)

    def business_signal(self, subject: str, body: str = "") -> Dict[str, str]:
        title = self._normalize(subject)
        text = self._normalize(f"{subject or ''} {body or ''}")
        if self.CLAIM.search(text):
            return {"category": "reclamation", "priority": "urgente", "suggested_action": "Examiner la reclamation"}
        if self.CONFIRMED.search(title):
            return {"category": "commande_confirmee", "priority": "suivi", "suggested_action": "Verifier le statut de la commande"}
        if self.ORDER.search(text):
            if self.CONFIRMED.search(text):
                return {"category": "commande_confirmee", "priority": "suivi", "suggested_action": "Verifier le statut de la commande"}
            return {"category": "commande_a_verifier", "priority": "haute", "suggested_action": "Verifier et traiter la commande"}
        if self.REQUEST.search(text):
            return {"category": "demande_commerciale", "priority": "haute", "suggested_action": "Preparer une reponse commerciale"}
        return {"category": "information", "priority": "normale", "suggested_action": "Consulter si necessaire"}

    def classify_many(self, messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        result = []
        for message in messages or []:
            enriched = dict(message)
            scope = self.classify(message.get("from", ""))
            subject, body = message.get("subject", ""), message.get("body", "")
            signal = self.business_signal(subject, body)
            enriched["scope"] = scope
            enriched.update(signal)
            enriched["urgent"] = scope != "perso" and (
                signal["priority"] in ("urgente", "haute") or self.is_urgent(subject, body)
            )
            result.append(enriched)
        return result

    def urgent_only(self, messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [m for m in self.classify_many(messages) if m["urgent"] and m["scope"] != "perso"]
