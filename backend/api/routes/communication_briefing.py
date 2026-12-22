"""Actionable summary from actual imported mailbox messages only.
No fabricated social posts, urgency scores or LLM claims.
"""
from fastapi import APIRouter
from backend.core.briefing.mailbox_reader import MailboxReader
from backend.core.briefing.mail_classifier import MailClassifier

router = APIRouter()


@router.get("/accounts/briefing")
def communication_briefing():
    reader = MailboxReader()
    messages = reader.read()
    classified = MailClassifier().classify_many(messages)
    professional = [m for m in classified if m.get("scope") == "pro"]
    urgent = [m for m in professional if m.get("urgent") is True]
    unknown = [m for m in classified if m.get("scope") == "inconnu"]
    def entry(m):
        return {
            "subject": m.get("subject") or "(sans objet)",
            "sender": m.get("from") or "",
            "date": m.get("date") or "",
            "source": "mailbox_import",
            "reason": "Marque urgent par les regles de tri configurees",
        }
    return {
        "source": "mailbox_import",
        "summary": {
            "messages": len(classified),
            "professional": len(professional),
            "urgent": len(urgent),
            "unclassified": len(unknown),
        },
        "urgent_items": [entry(m) for m in urgent[:30]],
        "social_posts": [],
        "social_status": "Aucune collecte sociale connectee",
        "errors": reader.errors,
    }
