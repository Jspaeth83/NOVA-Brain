"""
Lecture de la boite deposee, sans aucune autorisation.

Les fichiers sont dans l'espace de travail de NOVA : l'utilisateur
les a choisis par la boite de dialogue, il n'a jamais eu a connaitre
un chemin.

Formats acceptes :

    - un fichier .mbox  (export Gmail, Thunderbird, Outlook)
    - des .eml
    - un simple .txt, un message par ligne
"""

import email
import email.policy
import re
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List

from backend.core.storage.workspace import (
    Workspace,
)


class MailboxReader:

    MAX_MESSAGES = 500

    MAX_BODY = 600

    def __init__(self):

        self.workspace = (
            Workspace.current()
        )

        self.path = self.workspace.mailbox()

        self.errors: List[str] = []

    #
    # --------------------------------------------------
    # Lecture

    def read(self) -> List[Dict[str, Any]]:

        self.errors = []

        if not self.path.exists():

            return []

        messages: List[
            Dict[str, Any]
        ] = []

        for path in sorted(
            self.path.rglob("*")
        ):

            if not path.is_file():
                continue

            suffix = path.suffix.lower()

            if suffix == ".mbox":

                messages.extend(
                    self._read_mbox(path)
                )

            elif suffix == ".eml":

                single = self._read_eml(path)

                if single:

                    messages.append(single)

            elif suffix == ".txt":

                messages.extend(
                    self._read_txt(path)
                )

            if len(messages) >= self.MAX_MESSAGES:

                break

        return messages[: self.MAX_MESSAGES]

    def _clean(
        self,
        value: Any,
    ) -> str:

        return re.sub(
            r"\s+",
            " ",
            str(value or "").strip(),
        )

    def _date(
        self,
        header: Any,
    ) -> str:

        try:

            return parsedate_to_datetime(
                str(header)
            ).strftime("%Y-%m-%d")

        except Exception:

            return ""

    def _body(
        self,
        message,
    ) -> str:

        try:

            part = message.get_body(
                preferencelist=("plain",)
            )

            if part is not None:

                return self._clean(
                    part.get_content()
                )[: self.MAX_BODY]

        except Exception:

            pass

        try:

            if message.is_multipart():

                for part in message.walk():

                    if part.get_content_type() != (
                        "text/plain"
                    ):
                        continue

                    content = part.get_payload(
                        decode=True
                    )

                    if isinstance(
                        content,
                        bytes,
                    ):

                        content = content.decode(
                            "utf-8",
                            "replace",
                        )

                    return self._clean(
                        content
                    )[: self.MAX_BODY]

                return ""

            content = message.get_payload(
                decode=True
            )

            if isinstance(content, bytes):

                content = content.decode(
                    "utf-8",
                    "replace",
                )

            return self._clean(content)[
                : self.MAX_BODY
            ]

        except Exception:

            return ""

    def _read_mbox(
        self,
        path: Path,
    ) -> List[Dict[str, Any]]:

        messages = []

        try:

            import mailbox as mailbox_module

            box = mailbox_module.mbox(
                str(path)
            )

            for message in box:

                messages.append(
                    self._to_dict(message)
                )

                if len(messages) >= (
                    self.MAX_MESSAGES
                ):
                    break

            box.close()

        except Exception as error:

            self.errors.append(
                f"{path.name} : "
                f"{type(error).__name__}"
            )

        return messages

    def _read_eml(
        self,
        path: Path,
    ) -> Dict[str, Any] | None:

        try:

            with open(
                path,
                "rb",
            ) as handle:

                message = (
                    email.message_from_binary_file(
                        handle,
                        policy=(
                            email.policy.default
                        ),
                    )
                )

            return self._to_dict(message)

        except Exception as error:

            self.errors.append(
                f"{path.name} : "
                f"{type(error).__name__}"
            )

            return None

    def _read_txt(
        self,
        path: Path,
    ) -> List[Dict[str, Any]]:

        messages = []

        try:

            content = path.read_text(
                encoding="utf-8",
                errors="replace",
            )

        except Exception as error:

            self.errors.append(
                f"{path.name} : "
                f"{type(error).__name__}"
            )

            return []

        for line in content.splitlines():

            text = self._clean(line)

            if not text:
                continue

            messages.append(
                {
                    "from": "",
                    "subject": text[:160],
                    "date": "",
                    "body": "",
                    "source": path.name,
                }
            )

            if len(messages) >= self.MAX_MESSAGES:

                break

        return messages

    def _to_dict(
        self,
        message,
    ) -> Dict[str, Any]:

        return {
            "from": self._clean(
                message.get("From", "")
            ),
            "to": self._clean(
                message.get("To", "")
            ),
            "subject": self._clean(
                message.get("Subject", "")
            ),
            "date": self._date(
                message.get("Date")
            ),
            "body": self._body(message),
            "source": "Boite",
        }
