"""
Routes /accounts : les comptes de l'utilisateur.

L'utilisateur ne voit jamais un chemin de fichier : il choisit un
fichier dans la boite de dialogue, et NOVA le range lui-meme.

    GET  /accounts            etat des fournisseurs + boite deposee
    POST /accounts/rules      enregistre les regles de tri
    GET  /accounts/rules      regles en vigueur
    GET  /accounts/messages   messages tries, urgences en tete
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import List

from backend.core.briefing.account_registry import (
    AccountRegistry,
)
from backend.core.briefing.mail_classifier import (
    MailClassifier,
)
from backend.core.briefing.mailbox_reader import (
    MailboxReader,
)

router = APIRouter()


class RulesPayload(BaseModel):

    domains_pro: List[str] = []

    domains_perso: List[str] = []

    known_pro: List[str] = []

    known_perso: List[str] = []

    urgent_words: List[str] = []


@router.get("/accounts")
def get_accounts():

    registry = AccountRegistry()

    return {
        "providers": registry.status(),
        "mailbox": registry.mailbox_status(),
        "note": (
            "NOVA ne stocke jamais un mot de "
            "passe. La connexion se fait par "
            "autorisation chez le fournisseur, "
            "ou par depot d'un export de "
            "boite, au choix de l'utilisateur."
        ),
    }


@router.get("/accounts/rules")
def get_rules():

    classifier = MailClassifier()

    return classifier.config


@router.post("/accounts/rules")
def post_rules(payload: RulesPayload):

    classifier = MailClassifier()

    saved = classifier.save(
        payload.model_dump()
    )

    return {
        "success": saved,
        "rules": classifier.config,
        "message": (
            "Regles enregistrees."
            if saved
            else "Enregistrement impossible."
        ),
    }


@router.get("/accounts/messages")
def get_messages():

    reader = MailboxReader()

    messages = reader.read()

    classifier = MailClassifier()

    classified = classifier.classify_many(
        messages
    )

    professional = [
        message
        for message in classified
        if message["scope"] != "perso"
    ]

    urgent = [
        message
        for message in professional
        if message["urgent"]
    ]

    return {
        "total": len(classified),
        "professional": len(professional),
        "personal": len(classified)
        - len(professional),
        "unknown": len(
            [
                message
                for message in classified
                if message["scope"] == "inconnu"
            ]
        ),
        "urgent": urgent,
        "messages": classified,
        "errors": reader.errors,
        "note": (
            "Le tri pro / perso applique "
            "vos regles. Un message qu'aucune "
            "regle ne couvre reste 'inconnu' : "
            "NOVA ne devine pas."
        ),
    }
