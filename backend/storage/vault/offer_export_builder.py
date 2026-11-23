import json


class OfferExportBuilder:

    def build(
        self,
        offers: list,
    ):

        return json.dumps(
            offers,
            indent=4,
            ensure_ascii=False,
        )