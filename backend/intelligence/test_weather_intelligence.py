from backend.intelligence.weather_intelligence import (
    WeatherIntelligence,
)


def main():

    weather = (
        WeatherIntelligence()
    )

    print()
    print(
        "===== WEATHER INTELLIGENCE ====="
    )
    print()

    for signal in (
        weather.get_weather_signals()
    ):

        print(
            signal["title"]
        )

        print(
            f"Impact : "
            f"{signal['impact']}"
        )

        print(
            f"Importance : "
            f"{signal['importance']}"
        )

        print()


if __name__ == "__main__":
    main()