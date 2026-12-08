import json
from pathlib import Path


class SupplierMemory:

    def __init__(self):

        self.memory_file = (
            Path("vault")
            / "supplier_memory.json"
        )

        self._initialize()

    def _initialize(self):

        if not self.memory_file.exists():

            self._save({})

    def _load(self):

        with open(
            self.memory_file,
            "r",
            encoding="utf-8",
        ) as file:

            return json.load(file)

    def _save(
        self,
        data,
    ):

        with open(
            self.memory_file,
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False,
            )

    def save_supplier(
        self,
        supplier_name: str,
        data: dict,
    ):

        memory = self._load()

        memory[supplier_name] = data

        self._save(memory)

    def get_supplier(
        self,
        supplier_name: str,
    ):

        memory = self._load()

        return memory.get(
            supplier_name
        )

    def get_all_suppliers(self):

        return self._load()