"""
Comptes de l'utilisateur : mail et calendrier.

C'est l'utilisateur qui branche ses propres comptes, depuis
l'interface. NOVA ne stocke jamais un mot de passe.

Deux voies :

1. DEPOT D'UN EXPORT (immediat, aucune autorisation)
   L'utilisateur choisit un fichier dans la boite de dialogue ;
   l'application le range dans son espace. Aucun chemin a saisir.

2. CONNEXION OAuth (deux clics, une fois l'application declaree)
   Les identifiants d'application se deposent dans la
   configuration de l'espace de travail.

Le statut est toujours dit franchement.
"""

from pathlib import Path
from typing import Any
from typing import Dict
from typing import List

from backend.core.storage.workspace import (
    Workspace,
)


class AccountRegistry:

    CONFIG_NAME = "comptes.json"

    PROVIDERS = (
        {
            "id": "gmail",
            "name": "Gmail",
            "kind": "mail",
            "auth_url": (
                "https://accounts.google.com"
                "/o/oauth2/v2/auth"
            ),
            "scope": (
                "https://www.googleapis.com"
                "/auth/gmail.readonly"
            ),
            "doc": (
                "console.cloud.google.com : "
                "creer un projet, activer "
                "Gmail API, creer des "
                "identifiants OAuth"
            ),
        },
        {
            "id": "outlook",
            "name": "Outlook / Microsoft 365",
            "kind": "mail",
            "auth_url": (
                "https://login.microsoftonline.com"
                "/common/oauth2/v2.0/authorize"
            ),
            "scope": (
                "offline_access Mail.Read "
                "Calendars.Read"
            ),
            "doc": (
                "portal.azure.com : inscrire "
                "une application, ajouter "
                "Mail.Read et Calendars.Read"
            ),
        },
        {
            "id": "zoho",
            "name": "Zoho Mail",
            "kind": "mail",
            "auth_url": (
                "https://accounts.zoho.eu"
                "/oauth/v2/auth"
            ),
            "scope": (
                "ZohoMail.messages.READ"
            ),
            "doc": (
                "api-console.zoho.eu : creer "
                "un client, portee ZohoMail"
            ),
        },
        {
            "id": "googlecalendar",
            "name": "Google Agenda",
            "kind": "calendar",
            "auth_url": (
                "https://accounts.google.com"
                "/o/oauth2/v2/auth"
            ),
            "scope": (
                "https://www.googleapis.com"
                "/auth/calendar.readonly"
            ),
            "doc": (
                "console.cloud.google.com : "
                "activer Calendar API, "
                "reutiliser les identifiants"
            ),
        },
    )

    def __init__(self):

        self.workspace = (
            Workspace.current()
        )

        self.config = self.workspace.read_config(
            self.CONFIG_NAME,
            default={
                "clients": {},
                "connections": {},
            },
        )

    #
    # --------------------------------------------------
    # Etat

    def status(self) -> List[Dict[str, Any]]:

        clients = self.config.get(
            "clients",
        ) or {}

        connections = self.config.get(
            "connections",
        ) or {}

        rows = []

        for provider in self.PROVIDERS:

            entry = clients.get(
                provider["id"],
            ) or {}

            configured = bool(
                entry.get("client_id")
                and entry.get("client_secret")
            )

            connection = connections.get(
                provider["id"],
            ) or {}

            connected = bool(
                connection.get("token")
            )

            if connected:
                state = "connecte"

            elif configured:
                state = "pret a connecter"

            else:
                state = (
                    "identifiants a configurer"
                )

            rows.append(
                {
                    "id": provider["id"],
                    "name": provider["name"],
                    "kind": provider["kind"],
                    "configured": configured,
                    "connected": connected,
                    "state": state,
                    "how_to": provider["doc"],
                }
            )

        return rows

    #
    # --------------------------------------------------
    # Identifiants d'application

    def set_client(
        self,
        provider_id: str,
        client_id: str,
        client_secret: str,
    ) -> bool:

        valid = {
            provider["id"]
            for provider in self.PROVIDERS
        }

        if provider_id not in valid:

            return False

        clients = dict(
            self.config.get("clients")
            or {}
        )

        clients[provider_id] = {
            "client_id": str(
                client_id or ""
            ).strip(),
            "client_secret": str(
                client_secret or ""
            ).strip(),
        }

        self.config["clients"] = clients

        return self._save()

    def _save(self) -> bool:

        return self.workspace.write_config(
            self.CONFIG_NAME,
            self.config,
        )

    #
    # --------------------------------------------------
    # Boite deposee

    def mailbox_status(self) -> Dict[str, Any]:

        folder = self.workspace.mailbox()

        if not folder.exists():

            return {
                "files": 0,
                "usable": False,
                "message": (
                    "Aucun export depose. "
                    "Cliquez sur Deposer un "
                    "export pour choisir un "
                    "fichier de messages."
                ),
            }

        extensions = (
            ".mbox",
            ".eml",
            ".txt",
        )

        names = [
            path.name
            for path in sorted(
                folder.rglob("*")
            )
            if path.is_file()
            and path.suffix.lower()
            in extensions
        ]

        return {
            "files": len(names),
            "names": names[:20],
            "usable": bool(names),
            "message": (
                f"{len(names)} fichier(s) "
                "de messages integre(s)."
                if names
                else (
                    "Aucun export depose. "
                    "Cliquez sur Deposer un "
                    "export pour choisir un "
                    "fichier de messages."
                )
            ),
        }
