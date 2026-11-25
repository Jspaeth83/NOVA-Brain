from backend.core.memory.business_entity import (
    BusinessEntity,
)


class BusinessEntityRegistry:

    def __init__(self):

        self.entities: list[
            BusinessEntity
        ] = []

    def add(
        self,
        entity: BusinessEntity,
    ):

        self.entities.append(
            entity
        )

    def by_type(
        self,
        entity_type: str,
    ):

        return [
            entity
            for entity in self.entities
            if (
                entity.entity_type
                == entity_type
            )
        ]

    def count(
        self,
    ):

        return len(
            self.entities
        )

    def summary(
        self,
    ):

        result = {}

        for entity in self.entities:

            entity_type = (
                entity.entity_type
            )

            result[
                entity_type
            ] = result.get(
                entity_type,
                0,
            ) + 1

        return result