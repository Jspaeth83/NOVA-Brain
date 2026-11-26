from backend.core.home.home_command_center_builder import (
    HomeCommandCenterBuilder,
)

from backend.core.home.home_engine import (
    HomeEngine,
)


class HomeMasterBuilder:

    def __init__(self):

        self.home = (
            HomeEngine()
        )

        self.command_center = (
            HomeCommandCenterBuilder()
        )

    def build(
        self,
        memory,
        analysis,
    ):

        home = (
            self.home.build(
                memory,
                analysis,
            )
        )

        return {

            "home": home,

            "command_center": (
                self.command_center.build(
                    memory,
                    analysis,
                    home,
                )
            ),

        }