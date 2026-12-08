import json
from pathlib import Path


class ProductRegistry:

    def __init__(self):

        self.registry_file = (
            Path("vault")
            / "products.json"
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

    def register_products(
        self,
        supplier_name: str,
        products: list,
    ):

        data = self._load()

        if (
            supplier_name
            not in data
        ):

            data[
                supplier_name
            ] = []

        existing = set(
            data[
                supplier_name
            ]
        )

        existing.update(
            products
        )

        data[
            supplier_name
        ] = sorted(
            list(existing)
        )

        self._save(data)

    def get_products(
        self,
        supplier_name: str,
    ):

        data = self._load()

        return data.get(
            supplier_name,
            [],
        )