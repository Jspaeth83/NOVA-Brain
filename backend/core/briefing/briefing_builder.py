"""
Briefing : synthese parlable de la situation courante.

Produit une phrase courte, faite pour etre LUE A VOIX HAUTE ou
dictee, a partir des seules donnees reelles :

    - chiffre d'affaires et commissions (encaissees, a percevoir)
    - priorites du plan d'action
    - rendez-vous professionnels du jour, si un calendrier est
      connecte
    - mails urgents, si une boite mail est connectee

Aucune donnee n'est inventee : ce qui n'est pas disponible est
simplement tu. La phrase reste juste meme sans calendrier ni mail.
"""

from datetime import date
from typing import Any
from typing import Dict
from typing import List


class BriefingBuilder:

    MAX_PRIORITES = 3

    def build(
        self,
        memory=None,
        detection: Dict[str, Any] | None = None,
        plan: Dict[str, Any] | None = None,
        meetings: List[Dict[str, Any]] | None = None,
        urgent_mails: List[Dict[str, Any]] | None = None,
        commissions: Dict[str, Any] | None = None,
        reference: date | None = None,
    ) -> Dict[str, Any]:

        today = reference or date.today()

        detection = detection or {}

        plan = plan or {}

        meetings = meetings or []

        urgent_mails = urgent_mails or []

        revenue = float(
            detection.get("revenue", 0) or 0
        )

        commission = float(
            detection.get("commission", 0)
            or 0
        )

        settled = float(
            (commissions or {}).get(
                "total_settled",
                0,
            )
            or 0
        )

        pending = float(
            (commissions or {}).get(
                "total_pending",
                0,
            )
            or (commission - settled)
        )

        priorities = (
            plan.get("week", {}).get(
                "actions",
                [],
            )
        )[: self.MAX_PRIORITES]

        salary = []

        salary.append(
            f"Chiffre d'affaires suivi : "
            f"{self._money(revenue)}."
        )

        if commission > 0:

            sentence = (
                "Commissions : "
                f"{self._money(commission)}"
            )

            if settled > 0 or pending > 0:

                sentence += (
                    ", dont "
                    f"{self._money(settled)} "
                    "encaissees"
                )

                if pending > 0:

                    sentence += (
                        " et "
                        f"{self._money(pending)} "
                        "a percevoir"
                    )

            salary.append(
                sentence + "."
            )

        if priorities:

            titles = [
                self._clean(
                    action.get("title", "")
                )
                for action in priorities
            ]

            titles = [
                title
                for title in titles
                if title
            ]

            if titles:

                salary.append(
                    f"{len(titles)} "
                    "priorites : "
                    + "; ".join(titles)
                    + "."
                )

        if meetings:

            salary.append(
                f"{len(meetings)} "
                "rendez-vous "
                "professionnel"
                + ("s" if len(meetings) > 1 else "")
                + " aujourd'hui"
                + self._first_times(meetings)
                + "."
            )

        if urgent_mails:

            salary.append(
                f"{len(urgent_mails)} mail"
                + ("s" if len(urgent_mails) > 1 else "")
                + " urgent"
                + ("s" if len(urgent_mails) > 1 else "")
                + " a traiter"
                + self._first_subjects(urgent_mails)
                + "."
            )

        if not priorities and not meetings and not urgent_mails:

            salary.append(
                "Aucune urgence signalee."
            )

        return {
            "date": today.isoformat(),
            "spoken": " ".join(salary),
            "segments": {
                "revenue": revenue,
                "commission": commission,
                "settled": settled,
                "pending": pending,
                "priorities": [
                    {
                        "title": action.get(
                            "title",
                            "",
                        ),
                        "due": action.get(
                            "due_label",
                            "",
                        ),
                        "potential": action.get(
                            "potential",
                            0,
                        ),
                    }
                    for action in priorities
                ],
                "meetings": meetings,
                "urgent_mails": urgent_mails,
            },
            "sources": {
                "documents": True,
                "calendar": bool(meetings),
                "mail": bool(urgent_mails),
            },
        }

    #
    # --------------------------------------------------
    # Mise en forme parlable

    def _money(self, value: float) -> str:

        rounded = round(value, 0)

        integer = f"{int(rounded):,}".replace(
            ",",
            " ",
        )

        return f"{integer} euros"

    def _clean(self, text: str) -> str:

        cleaned = str(text or "").strip()

        for prefix in (
            "Capitaliser sur ",
            "Developper ",
            "Reduire la dependance a ",
            "Relancer ",
            "Securiser ",
            "Diversifier ",
            "Elargir ",
        ):

            if cleaned.startswith(prefix):

                cleaned = cleaned[
                    len(prefix) :
                ].strip()

                break

        return cleaned

    def _first_times(
        self,
        meetings: List[Dict[str, Any]],
    ) -> str:

        times = []

        for meeting in meetings[:3]:

            moment = meeting.get(
                "time",
                "",
            )

            if moment:
                times.append(str(moment))

        if not times:
            return ""

        return " (" + ", ".join(times) + ")"

    def _first_subjects(
        self,
        mails: List[Dict[str, Any]],
    ) -> str:

        subjects = []

        for mail in mails[:3]:

            subject = str(
                mail.get("subject", "")
            ).strip()

            if subject:

                subjects.append(
                    subject[:48]
                )

        if not subjects:
            return ""

        return " : " + ", ".join(subjects)
