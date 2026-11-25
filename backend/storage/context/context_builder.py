from pathlib import Path

from backend.storage.context.business_context import (
    BusinessContext,
)


class ContextBuilder:

    def build(
        self,
        file_path: str,
    ) -> BusinessContext:

        path = Path(file_path)

        parts = [
            part.replace("\\", "/")
            for part in path.parts
        ]

        context = BusinessContext()

        context.document = path.name

        context.extension = (
            path.suffix.lower()
        )

        supplier_roots = [
            "Suppliers",
            "Fournisseurs",
        ]

        try:

            supplier_index = None

            for root in supplier_roots:

                if root in parts:
                    supplier_index = (
                        parts.index(root) + 1
                    )
                    break

            if supplier_index is not None:
                context.supplier = (
                    parts[supplier_index]
                )

        except Exception:
            pass

        try:

            if context.supplier:

                supplier_position = (
                    parts.index(
                        context.supplier
                    )
                )

                remaining = (
                    parts[
                        supplier_position + 1 :
                    ]
                )

                if len(remaining) >= 1:
                    context.domain = (
                        remaining[0]
                    )

                if len(remaining) >= 2:
                    context.category = (
                        remaining[1]
                    )

                if len(remaining) >= 3:
                    context.subcategory = (
                        remaining[2]
                    )

        except Exception:
            pass

        return context