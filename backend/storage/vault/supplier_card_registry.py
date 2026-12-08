import json
from pathlib import Path


class SupplierCardRegistry:

    def __init__(self):

        self.registry_file = (
            Path("vault")
            / "supplier_cards.json"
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
        supplier_name: str,
        card: dict,
    ):

        data = self._load()

        data[supplier_name] = card

        self._save(data)

    def get_card(
        self,
        supplier_name: str,
    ):

        data = self._load()

        return data.get(
            supplier_name
        )

    def get_all_cards(self):

        return self._load()