import re


class ContactDiscoveryPipeline:

    EMAIL_PATTERN = re.compile(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
    )

    def discover(
        self,
        text: str,
    ):

        emails = sorted(
            set(
                self.EMAIL_PATTERN.findall(
                    text
                )
            )
        )

        return {
            "contacts_count":
            len(emails),
            "emails":
            emails,
        }