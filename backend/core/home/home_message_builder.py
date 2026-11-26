class HomeMessageBuilder:

    def build(
        self,
        home_dashboard,
    ):

        opportunities = (
            home_dashboard[
                "home"
            ][
                "summary"
            ]
        )

        priority = (
            home_dashboard[
                "home"
            ][
                "priority"
            ]
        )

        return {

            "title": (
                "Voici ce qui mérite "
                "votre attention."
            ),

            "message": (
                f"{opportunities['message']} "
                f"Priorité actuelle : "
                f"{priority['title']}."
            ),

        }