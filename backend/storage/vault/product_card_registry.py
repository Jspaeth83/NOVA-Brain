import json
from pathlib import Path


class ProductCardRegistry:

    def __init__(self):

        self.registry_file = (
            Path("vault")
            / "product_cards.json"
        )

        self._initialize()

    def _initialize(self):

        if not self.registry_file.exists():

            self._save({})

    def _load(self):

        with open(
            self.registry_file,
            "r",
            encoding="utf-8",
        ) as file:

            return json.load(file)

    def _save(
        self,
        data,
    ):

        with open(
            self.registry_file,
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False,
            )

    def save_card(
        self,
        card: dict,
    ):

        data = self._load()

        data[
            card["name"]
        ] = card

        self._save(data)

    def get_card(
        self,
        product_name: str,
    ):

        data = self._load()

        return data.get(
            product_name
        )