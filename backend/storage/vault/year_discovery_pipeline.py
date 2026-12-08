import re


class YearDiscoveryPipeline:

    YEAR_PATTERN = re.compile(
        r"\b(20\d{2})\b"
    )

    def discover(
        self,
        text: str,
    ):

        years = sorted(
            set(
                self.YEAR_PATTERN.findall(
                    text
                )
            )
        )

        return {
            "years_count":
            len(years),
            "years":
            years,
        }