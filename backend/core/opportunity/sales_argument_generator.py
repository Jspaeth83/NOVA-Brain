class SalesArgumentGenerator:

    def generate(
        self,
        product_name: str,
        channel: str,
    ) -> str:

        name = product_name.upper()

        if channel == "CHR":

            return (
                "Mettre en avant la valeur "
                "ajoutée, la montée en gamme "
                "et la marge par bouteille."
            )

        if channel == "CAVISTES":

            return (
                "Mettre en avant "
                "l'originalité produit, "
                "l'histoire de la marque "
                "et la dégustation."
            )

        if channel == "GMS":

            return (
                "Mettre en avant la "
                "rotation, le prix de vente "
                "et le potentiel volume."
            )

        return (
            "Argumentaire commercial "
            "générique."
        )