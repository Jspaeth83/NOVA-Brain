class HomeMorningBriefingBuilder:

    def build(
        self,
        home,
    ):

        greeting = home.get(
            "greeting",
            {},
        )

        summary = home.get(
            "summary",
            {},
        )

        priority = home.get(
            "priority",
            {},
        )

        return {

            "title": (
                f"{greeting.get('greeting', 'Bonjour')}."
            ),

            "subtitle": (
                "Voici ce qui mérite "
                "votre attention aujourd'hui."
            ),

            "summary": (
                summary.get(
                    "message",
                    "",
                )
            ),

            "priority": (
                priority.get(
                    "title",
                    "",
                )
            ),

            "priority_message": (
                priority.get(
                    "message",
                    "",
                )
            ),

            "impact": (
                priority.get(
                    "impact",
                    0,
                )
            ),

        }