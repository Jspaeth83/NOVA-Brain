"""
Routes /accounts : les comptes de l'utilisateur.

GET  /accounts          etat des fournisseurs + boite deposee
GET  /accounts/template la forme attendue de comptes.json
GET  /accounts/messages les messages lus depuis vault/Mailbox,
                        tries pro / perso et urgences

Aucun mot de passe n'est jamais demande ni stocke.
"""

from fastapi import APIRouter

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

VAULT_PATH = "vault"


@router.get("/accounts")
def get_accounts():

    registry = AccountRegistry(
        VAULT_PATH
    )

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


@router.get("/accounts/template")
def get_accounts_template():

    registry = AccountRegistry(
        VAULT_PATH
    )

    return {
        "config_path": str(
            registry.path
        ),
        "exists": registry.path.exists(),
        "expected_shape": (
            registry.template()
        ),
    }


@router.get("/accounts/messages")
def get_messages():

    reader = MailboxReader(VAULT_PATH)

    messages = reader.read()

    classifier = MailClassifier(
        VAULT_PATH
    )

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
            "Le tri pro / perso applique vos "
            "regles declarees dans "
            "vault/mail.json. Un message "
            "qu'aucune regle ne couvre reste "
            "'inconnu' : NOVA ne devine pas."
        ),
    }
