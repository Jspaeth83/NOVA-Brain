"""
Fabrique des documents de commande, en Excel.

POURQUOI EXCEL ET PAS PDF : l'utilisateur veut pouvoir retoucher le
document apres coup — corriger une quantite, ajouter une ligne
oubliee, changer une mention. Un PDF est fige ; un classeur reste
modifiable dans Excel, LibreOffice ou Google Sheets.

DEUX MODES :

  - le MODELE vierge, a remplir soi-meme dans Excel ;
  - le DOCUMENT rempli, pre-rempli depuis une commande du registre.

EMPLACEMENT : Documents\NOVA\Commandes. Un dossier visible,
sauvegardable, imprimable — pas un dossier cache. Le dossier peut
etre remplace par un autre, choisi par l'utilisateur.
"""

from datetime import date
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List

from backend.core.orders.order_registry import (
    OrderRegistry,
)
from backend.core.storage.workspace import (
    Workspace,
)


class OrderDocument:

    FOLDER_NAME = "NOVA"

    SUBFOLDER = "Commandes"

    HEADERS = (
        "Reference",
        "Designation",
        "EAN",
        "Quantite",
        "Unite",
        "Prix unitaire HT",
        "Remise %",
        "Total HT",
    )

    #
    # --------------------------------------------------
    # Emplacement

    @staticmethod
    def default_folder() -> Path:

        """
        Documents\NOVA\Commandes sous Windows, le dossier
        Documents de la session ailleurs.

        Si aucun dossier Documents n'existe, on retombe sur le
        dossier de donnees : mieux vaut un emplacement convenable
        qu'une erreur.
        """

        home = Path.home()

        candidates = (
            home / "Documents",
            home / "OneDrive" / "Documents",
            home / "Documenti",
        )

        for candidate in candidates:

            if candidate.is_dir():

                return (
                    candidate
                    / OrderDocument.FOLDER_NAME
                    / OrderDocument.SUBFOLDER
                )

        return (
            Workspace.current().root()
            / OrderDocument.SUBFOLDER
        )

    def ensure_folder(
        self,
        folder: str = "",
    ) -> Path:

        target = (
            Path(folder).expanduser()
            if folder
            else self.default_folder()
        )

        target.mkdir(parents=True, exist_ok=True)

        return target

    #
    # --------------------------------------------------
    # Construction du classeur

    def _write_header(
        self,
        sheet,
        order: Dict[str, Any],
        company: Dict[str, str],
        title: str,
    ) -> int:

        from openpyxl.styles import Font

        bold = Font(bold=True)

        sheet["A1"] = title
        sheet["A1"].font = Font(bold=True, size=14)

        sheet["A3"] = "Emetteur"
        sheet["A3"].font = bold
        sheet["B3"] = company.get("name", "")
        sheet["B4"] = company.get("address", "")
        sheet["B5"] = (
            f"{company.get('postal', '')} "
            f"{company.get('city', '')}"
        ).strip()
        sheet["B6"] = company.get("email", "")
        sheet["B7"] = company.get("phone", "")

        sheet["D3"] = "Numero"
        sheet["D3"].font = bold
        sheet["E3"] = order.get("number", "")
        sheet["D4"] = "Date"
        sheet["D4"].font = bold
        sheet["E4"] = order.get("created", "")
        sheet["D5"] = "Fournisseur"
        sheet["D5"].font = bold
        sheet["E5"] = order.get("supplier", "")
        sheet["D6"] = "Client"
        sheet["D6"].font = bold
        sheet["E6"] = order.get("client", "")

        if company.get("siret"):

            sheet["D7"] = "SIRET"
            sheet["D7"].font = bold
            sheet["E7"] = company.get("siret", "")

        sheet.column_dimensions["A"].width = 14
        sheet.column_dimensions["B"].width = 34
        sheet.column_dimensions["C"].width = 14
        sheet.column_dimensions["D"].width = 16
        sheet.column_dimensions["E"].width = 28

        return 9

    def _write_table(
        self,
        sheet,
        start: int,
        lines: List[Dict[str, Any]],
    ) -> int:

        from openpyxl.styles import Font
        from openpyxl.utils import get_column_letter

        bold = Font(bold=True)

        for index, header in enumerate(
            self.HEADERS,
            start=1,
        ):

            cell = sheet.cell(
                row=start, column=index
            )

            cell.value = header

            cell.font = bold

        widths = (
            22,
            42,
            16,
            10,
            10,
            16,
            10,
            14,
        )

        for index, width in enumerate(
            widths,
            start=1,
        ):

            letter = get_column_letter(index)

            current = (
                sheet.column_dimensions[
                    letter
                ].width
                or 0
            )

            if width > current:

                sheet.column_dimensions[
                    letter
                ].width = width

        row = start + 1

        for line in lines:

            quantity = self._number(
                line.get("quantity")
            )

            price = self._number(
                line.get("price")
            )

            discount = self._number(
                line.get("discount")
            )

            total = quantity * price

            if discount:

                total *= 1 - discount / 100

            values = (
                line.get("reference", ""),
                line.get("name", ""),
                line.get("ean", ""),
                quantity,
                line.get("unit", "U"),
                price,
                discount,
                round(total, 2),
            )

            for index, value in enumerate(
                values,
                start=1,
            ):

                sheet.cell(
                    row=row, column=index
                ).value = value

            row += 1

        #
        # Quelques lignes vides pour completer a la main.
        #
        for _ in range(4):

            row += 1

        return row

    def _write_totals(
        self,
        sheet,
        row: int,
        order: Dict[str, Any],
    ) -> None:

        from openpyxl.styles import Font

        bold = Font(bold=True)

        sheet.cell(
            row=row, column=7
        ).value = "Total HT"

        sheet.cell(
            row=row, column=7
        ).font = bold

        sheet.cell(
            row=row, column=8
        ).value = order.get("total_ht", 0.0)

        sheet.cell(
            row=row + 1, column=7
        ).value = (
            f"TVA {order.get('vat_rate', 20)} %"
        )

        sheet.cell(
            row=row + 1, column=8
        ).value = order.get("total_vat", 0.0)

        sheet.cell(
            row=row + 2, column=7
        ).value = "Total TTC"

        sheet.cell(
            row=row + 2, column=7
        ).font = bold

        sheet.cell(
            row=row + 2, column=8
        ).value = order.get("total_ttc", 0.0)

        sheet.cell(
            row=row + 5, column=1
        ).value = "Conditions"

        sheet.cell(
            row=row + 5, column=1
        ).font = bold

        sheet.cell(
            row=row + 6, column=1
        ).value = order.get("note", "")

    #
    # --------------------------------------------------
    # Ecriture du fichier

    def build(
        self,
        order: Dict[str, Any],
        folder: str = "",
        filename: str = "",
    ) -> Dict[str, Any]:

        import openpyxl

        company = OrderRegistry().company()

        is_proforma = bool(
            order.get("proforma_number")
        )

        if is_proforma:

            title = "FACTURE PRO FORMA"

            number = order.get(
                "proforma_number", ""
            )

        else:

            title = "BON DE COMMANDE"

            number = order.get("number", "")

        workbook = openpyxl.Workbook()

        sheet = workbook.active

        sheet.title = "Document"

        start = self._write_header(
            sheet, order, company, title
        )

        row = self._write_table(
            sheet,
            start,
            order.get("lines", []),
        )

        self._write_totals(sheet, row + 1, order)

        target_folder = self.ensure_folder(folder)

        if not filename:

            safe_supplier = "".join(
                character
                for character in order.get(
                    "supplier", "fournisseur"
                )
                if character.isalnum()
                or character in " -_."
            ).strip()

            filename = (
                f"{number} "
                f"{safe_supplier or 'fournisseur'}.xlsx"
            )

        if not filename.lower().endswith(".xlsx"):

            filename = f"{filename}.xlsx"

        target = target_folder / filename

        try:

            workbook.save(str(target))

        except Exception as error:

            return {
                "success": False,
                "message": (
                    "Ecriture impossible : "
                    f"{type(error).__name__}"
                ),
                "path": str(target_folder),
            }

        return {
            "success": True,
            "path": str(target),
            "folder": str(target_folder),
            "filename": filename,
            "number": number,
            "title": title,
            "message": (
                f"{title} {number} enregistre."
            ),
        }

    def build_template(
        self,
        kind: str = "commande",
        folder: str = "",
    ) -> Dict[str, Any]:

        order: Dict[str, Any] = {
            "number": "CMD-AAAA-0000",
            "supplier": "",
            "client": "",
            "created": date.today().isoformat(),
            "lines": [
                {
                    "reference": "",
                    "name": "",
                    "ean": "",
                    "quantity": 1,
                    "unit": "U",
                    "price": 0.0,
                    "discount": 0.0,
                }
                for _ in range(12)
            ],
            "note": (
                "Conditions de reglement, delai de "
                "livraison, adresse d'expedition."
            ),
            "total_ht": 0.0,
            "total_vat": 0.0,
            "total_ttc": 0.0,
            "vat_rate": OrderRegistry.TVA_DEFAULT,
        }

        if kind == "proforma":

            order["proforma_number"] = "PF-AAAA-0000"

            order["number"] = "PF-AAAA-0000"

        result = self.build(
            order,
            folder,
            f"MODELE {kind} NOVA.xlsx",
        )

        if result.get("success"):

            result["message"] = (
                "Modele vierge enregistre. Ouvrez-le "
                "dans Excel pour le remplir."
            )

        return result

    #
    # --------------------------------------------------
    # Outils

    @staticmethod
    def _number(value: Any) -> float:

        if isinstance(value, bool):

            return 0.0

        if isinstance(value, (int, float)):

            return float(value)

        if value is None:

            return 0.0

        try:

            return float(str(value).replace(",", "."))

        except ValueError:

            return 0.0
