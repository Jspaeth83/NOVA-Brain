"""
Routes /briefing : le resume parlable de la situation.

Sert l'assistant vocal de l'interface : une phrase courte, construite
sur les donnees reelles, que le navigateur lit a voix haute avec sa
propre synthese (gratuite, aucune cle).

La boite mail deposee dans vault/Mailbox est lue si elle existe :
les urgences professionnelles entrent alors dans la phrase. Sans
boite deposee, le briefing reste juste et les omet.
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

VAULT_PATH = "vault"


@router.get("/briefing")
def get_briefing():

    builder = UniversalMemoryBuilderV3(
        VAULT_PATH
    )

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

    #
    # Urgences issues de la boite deposee, si elle existe.
    #

    urgent = []

    mailbox_note = ""

    try:

        messages = MailboxReader(
            VAULT_PATH
        ).read()

        if messages:

            classified = MailClassifier(
                VAULT_PATH
            ).classify_many(messages)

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
