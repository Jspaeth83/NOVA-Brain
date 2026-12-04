"""
Comptes de l'utilisateur : mail et calendrier.

Principe : c'est L'UTILISATEUR qui branche ses propres comptes,
depuis l'application. NOVA ne stocke jamais un mot de passe.

Deux voies, de la plus simple a la plus complete :

1. DEPOT D'UN EXPORT (immediat, aucune autorisation)
   L'utilisateur depose dans vault/Mailbox/ un export de sa boite
   (.mbox, ou un dossier de .eml / .txt). NOVA lit les messages,
   les trie pro / perso et repere les urgences. Rien a configurer.

2. CONNEXION OAuth (deux clics, une fois l'application declaree)
   L'utilisateur clique sur Connecter, son navigateur va chez le
   fournisseur, il autorise, NOVA recoit un jeton revocable.
   Les identifiants d'application se deposent dans
   vault/comptes.json : ils appartiennent a l'editeur du logiciel,
   pas a l'utilisateur final.

Le statut est toujours dit franchement : configure, non configure,
connecte.
"""

import json
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List


class AccountRegistry:

    CONFIG_NAME = "comptes.json"

    PROVIDERS = (
        {
            "id": "gmail",
            "name": "Gmail",
            "kind": "mail",
            "auth_url": (
                "https://accounts.google.com/o/oauth2/v2/auth"
            ),
            "scope": (
                "https://www.googleapis.com/auth/gmail.readonly"
            ),
            "doc": (
                "console.cloud.google.com : creer un "
                "projet, activer Gmail API, creer des "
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
                "offline_access Mail.Read Calendars.Read"
            ),
            "doc": (
                "portal.azure.com : inscrire une "
                "application, ajouter les permissions "
                "Mail.Read et Calendars.Read"
            ),
        },
        {
            "id": "zoho",
            "name": "Zoho Mail",
            "kind": "mail",
            "auth_url": (
                "https://accounts.zoho.eu/oauth/v2/auth"
            ),
            "scope": (
                "ZohoMail.messages.READ"
            ),
            "doc": (
                "api-console.zoho.eu : creer un "
                "client, portee ZohoMail"
            ),
        },
        {
            "id": "googlecalendar",
            "name": "Google Agenda",
            "kind": "calendar",
            "auth_url": (
                "https://accounts.google.com/o/oauth2/v2/auth"
            ),
            "scope": (
                "https://www.googleapis.com/auth/"
                "calendar.readonly"
            ),
            "doc": (
                "console.cloud.google.com : activer "
                "Calendar API, reutiliser les "
                "identifiants OAuth"
            ),
        },
    )

    def __init__(
        self,
        vault_path: str = "vault",
    ):

        self.vault_path = vault_path

        self.path = (
            Path(vault_path)
        ) / self.CONFIG_NAME

        self.mailbox_path = (
            Path(vault_path) / "Mailbox"
        )

        self.config = self._load()

    def _load(self) -> Dict[str, Any]:

        default = {
            "clients": {},
            "connections": {},
        }

        if not self.path.exists():

            return default

        try:

            content = json.loads(
                self.path.read_text(
                    encoding="utf-8"
                )
            )

        except Exception:

            return default

        if isinstance(
            content.get("clients"),
            dict,
        ):

            default["clients"] = (
                content["clients"]
            )

        if isinstance(
            content.get("connections"),
            dict,
        ):

            default["connections"] = (
                content["connections"]
            )

        return default

    def template(self) -> Dict[str, Any]:

        return {
            "clients": {
                "gmail": {
                    "client_id": "",
                    "client_secret": "",
                },
                "outlook": {
                    "client_id": "",
                    "client_secret": "",
                },
                "zoho": {
                    "client_id": "",
                    "client_secret": "",
                },
                "googlecalendar": {
                    "client_id": "",
                    "client_secret": "",
                },
            },
            "connections": {},
        }

    #
    # --------------------------------------------------
    # Etat de chaque fournisseur

    def status(self) -> List[Dict[str, Any]]:

        clients = self.config.get(
            "clients",
        )

        connections = self.config.get(
            "connections",
        )

        rows = []

        for provider in self.PROVIDERS:

            entry = clients.get(
                provider["id"],
                {},
            )

            configured = bool(
                entry.get("client_id")
                and entry.get("client_secret")
            )

            connected = bool(
                connections.get(
                    provider["id"],
                    {},
                ).get("token")
            )

            if connected:
                state = "connecte"

            elif configured:
                state = "pret a connecter"

            else:
                state = "identifiants a configurer"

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
    # Depot d'un export de boite

    def mailbox_status(self) -> Dict[str, Any]:

        if not self.mailbox_path.exists():

            return {
                "exists": False,
                "files": 0,
                "usable": False,
                "message": (
                    "Dossier Mailbox absent. "
                    "L'utilisateur peut y deposer "
                    "un export de sa boite pour "
                    "demarrer sans aucune "
                    "autorisation."
                ),
            }

        extensions = (
            ".mbox",
            ".eml",
            ".txt",
        )

        files = []

        for path in sorted(
            self.mailbox_path.rglob("*")
        ):

            if not path.is_file():
                continue

            if path.suffix.lower() not in extensions:
                continue

            files.append(path.name)

        return {
            "exists": True,
            "path": str(
                self.mailbox_path
            ),
            "files": len(files),
            "names": files[:20],
            "usable": bool(files),
            "message": (
                f"{len(files)} fichier(s) de "
                "messages trouve(s)."
                if files
                else (
                    "Aucun export depose. "
                    "Deposez un .mbox ou des "
                    ".eml dans vault/Mailbox."
                )
            ),
        }
