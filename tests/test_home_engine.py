from backend.core.memory.business_memory import (
    BusinessMemory,
)

from backend.core.home.home_engine import (
    HomeEngine,
)


def main():

    memory = BusinessMemory()

    memory.add_opportunity(
        {
            "client": "Client Test",
            "revenue": 5000,
        }
    )

    analysis = {

        "clients_risque": [
            {
                "client": "Client A",
            }
        ],

        "clients_potentiel": [
            {
                "client": "Client B",
                "score": 95,
                "revenue": 5000,
            }
        ],

        "recommendations": [
            {
                "title": "Relancer Client B",
                "reason": "Fort potentiel",
                "impact": 5000,
            }
        ],

        "priorite_1": {
            "title": "Relancer Client B",
            "reason": "Fort potentiel",
            "impact": 5000,
        },

        "actions_semaine": [],
    }

    result = (
        HomeEngine().build(
            memory,
            analysis,
        )
    )

    print(result)


if __name__ == "__main__":
    main()