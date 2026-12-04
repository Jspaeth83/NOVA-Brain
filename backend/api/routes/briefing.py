"""
Routes /briefing : le resume parlable de la situation.

Une phrase courte, construite sur les donnees reelles, que le
navigateur lit a voix haute avec sa propre synthese vocale
(gratuite, aucune cle, aucun service externe).
"""

from fastapi import APIRouter

from backend.core.brain.action_planner import (
    ActionPlanner,
)
from backend.core.briefing.briefing_builder import (
    BriefingBuilder,
)
from backend.core.briefing.mail_classifier import (
    MailClassifier,
)
from backend.core.briefing.mailbox_reader import (
    MailboxReader,
)
from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)
from backend.intelligence.opportunity_detector import (
    OpportunityDetector,
)

router = APIRouter()


@router.get("/briefing")
def get_briefing():

    builder = UniversalMemoryBuilderV3()

    memory = builder.build()

    detection = OpportunityDetector().detect(
        getattr(memory, "sales", [])
    )

    shares = {
        row["supplier"]: row["share"]
        for row in detection.get(
            "supplier_dependency",
            [],
        )
    }

    plan = ActionPlanner().build(
        detection["opportunities"],
        detection["risks"],
        portfolio=builder.portfolio,
        supplier_shares=shares,
    )

    urgent = []

    mailbox_note = ""

    try:

        messages = MailboxReader().read()

        if messages:

            classified = MailClassifier().classify_many(
                messages
            )

            urgent = [
                {
                    "subject": message.get(
                        "subject",
                        "",
                    ),
                    "from": message.get(
                        "from",
                        "",
                    ),
                    "date": message.get(
                        "date",
                        "",
                    ),
                }
                for message in classified
                if message["urgent"]
                and message["scope"] != "perso"
            ]

            if not urgent:

                mailbox_note = (
                    f"{len(messages)} message(s) "
                    "lus, aucune urgence "
                    "professionnelle."
                )

    except Exception as error:

        mailbox_note = (
            "Boite non lue : "
            f"{type(error).__name__}"
        )

    commissions = {
        "total_settled": getattr(
            builder,
            "commission_settled",
            0.0,
        ),
        "total_pending": round(
            detection["commission"]
            - getattr(
                builder,
                "commission_settled",
                0.0,
            ),
            2,
        ),
    }

    result = BriefingBuilder().build(
        memory=memory,
        detection=detection,
        plan=plan,
        urgent_mails=urgent,
        commissions=commissions,
    )

    result["mailbox_note"] = mailbox_note

    return result
