from datetime import datetime


class HomeGreetingBuilder:

    def build(self):

        hour = datetime.now().hour

        if hour < 12:

            greeting = "Bonjour"

        elif hour < 18:

            greeting = "Bon après-midi"

        else:

            greeting = "Bonsoir"

        return {
            "greeting": greeting,
            "date": datetime.now().strftime(
                "%d/%m/%Y"
            ),
        }