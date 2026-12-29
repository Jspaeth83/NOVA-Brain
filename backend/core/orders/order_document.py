"""
Fabrique des documents de commande, en Excel.

POURQUOI EXCEL ET PAS PDF : l'utilisateur veut pouvoir retoucher le
document apres coup — corriger une quantite, ajouter une ligne
oubliee, changer une mention. Un PDF est fige ; un classeur reste
modifiable dans Excel, LibreOffice ou Google Sheets.

DEUX MODES :

  - le MODELE vierge, a remplir soi-meme dans Excel ;
  - le DOCUMENT rempli, pre-rempli depuis une commande du registre.

MISE EN PAGE : celle des documents commerciaux reellement utilises
par l'utilisateur. Bandeau de titre, bloc emetteur a gauche, bloc
client a droite, reference et date en haut a droite, tableau des
articles avec les intitules metier (GENCOD, QUANTITE EN
BOUTEILLES, OFFRES), totaux calcules par formules, puis un bloc de
conditions generales en texte courant.

MENTIONS LEGALES : elles figurent sur le document, en texte suivi,
sans parentheses ni abreviations, dimensionnees pour tenir sur une
seule page A4 avec le reste.

EMPLACEMENT : le dossier Commandes du dossier Documents de la
session, visible, sauvegardable et imprimable. Le dossier peut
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

    #
    # Intitules du tableau, repris des documents de l'utilisateur.
    #
    HEADERS = (
        "DESCRIPTION",
        "GENCOD",
        "QUANTITE EN BOUTEILLES",
        "OFFRES",
        "PRIX UNITAIR E HT",
        "PRIX TOTAL HT",
    )

    HEADER_WIDTHS = (
        38,
        15,
        12,
        12,
        12,
        13,
    )

    #
    # Conditions generales : un paragraphe par entree. Elles sont
    # assemblees depuis les documents clients et developpees pour
    # rester lisibles sans parentheses.
    #
    LEGAL = (
        (
            "Clause de reserve de propriete. Conformement aux "
            "dispositions de la loi du 12 mai 1980, le vendeur "
            "reste proprietaire des marchandises jusqu'au paiement "
            "integral du montant de la facture."
        ),
        (
            "Reglement. Paiement net, sans escompte. A l'expiration "
            "du delai de paiement et apres une mise en demeure "
            "restee infructueuse, une indemnite forfaitaire de "
            "compensation de recouvrement de 40 EUR, fixee par le "
            "decret du 2 octobre 2012, sera reclamee en sus des "
            "penalites de retard. Ces penalites sont calculees sur "
            "le montant TTC de la facture, a un taux d'interet qui "
            "ne peut etre inferieur a une fois et demie le taux "
            "d'interet legal en vigueur."
        ),
        (
            "Penalites de retard. Tout retard de paiement entraine "
            "de plein droit l'exigibilite des sommes dues et "
            "l'application des penalites ci-dessus, sans qu'une mise "
            "en demeure soit necessaire au-dela de la premiere."
        ),
        (
            "Juridiction. Tout litige relatif a la validite, "
            "l'interpretation ou l'execution des presentes est "
            "soumis au tribunal competent de Colmar."
        ),
        (
            "Nature du document. Le present document est etabli a "
            "titre de bon de commande ou de facture pro forma. Il ne "
            "vaut pas facture definitive et n'emporte aucune "
            "obligation de paiement avant la livraison effective "
            "des marchandises."
        ),
        (
            "Transport et reclamations. Les marchandises voyagent "
            "aux risques et perils du destinataire. Toute "
            "reclamation portant sur la marchandise doit etre "
            "formulee dans les trois jours suivant la reception, "
            "par ecrit."
        ),
        (
            "TVA. Le taux de TVA applique est celui en vigueur a la "
            "date de facturation. Les frais de port sont soumis au "
            "meme taux que les marchandises."
        ),
    )

    # Nombre de lignes vides offertes a la saisie dans un modele.
    BLANK_ROWS = 6

    #
    # --------------------------------------------------
    # Emplacement

    @staticmethod
    def default_folder() -> Path:

        """
        Le dossier Commandes sous Documents de la session.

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
    # Styles

    @staticmethod
    def _styles() -> Dict[str, Any]:

        from openpyxl.styles import Border
        from openpyxl.styles import Font
        from openpyxl.styles import PatternFill
        from openpyxl.styles import Side

        thin = Side(style="thin", color="A6A6A6")

        return {
            "title": Font(size=16, bold=True),
            "bold": Font(size=11, bold=True),
            "plain": Font(size=11),
            "small": Font(size=9),
            "legal": Font(size=8),
            "legal_title": Font(size=9, bold=True),
            "border": Border(
                left=thin, right=thin, top=thin, bottom=thin
            ),
            "fill": PatternFill("solid", fgColor="E9E9E9"),
        }

    #
    # --------------------------------------------------
    # Bandeau et blocs emetteur / client

    def _write_identity(
        self,
        sheet,
        order: Dict[str, Any],
        company: Dict[str, str],
        title: str,
        number: str,
        styles: Dict[str, Any],
    ) -> None:

        from openpyxl.styles import Alignment

        sheet.merge_cells("A1:F1")
        sheet["A1"] = title
        sheet["A1"].font = styles["title"]
        sheet["A1"].alignment = Alignment(horizontal="center")
        sheet.row_dimensions[1].height = 26

        sheet["A3"] = "EMETTEUR"
        sheet["A3"].font = styles["bold"]

        emitter = (
            "Raison sociale :",
            "Adresse :",
            "Code postal et ville :",
            "Telephone :",
            "Adresse mail :",
            "N° SIRET :",
            "N° TVA intracommunautaire :",
            "Code APE :",
            "Capital social :",
            "RCS :",
            "IBAN / BIC :",
        )

        for offset, label in enumerate(emitter, start=4):

            sheet[f"A{offset}"] = label
            sheet[f"A{offset}"].font = styles["small"]

        values = (
            company.get("name", ""),
            company.get("address", ""),
            (
                f"{company.get('postal', '')} "
                f"{company.get('city', '')}"
            ).strip(),
            company.get("phone", ""),
            company.get("email", ""),
            company.get("siret", ""),
            company.get("vat", ""),
            "",
            "",
            "",
            "",
        )

        for offset, value in enumerate(values, start=4):

            sheet[f"B{offset}"] = value
            sheet[f"B{offset}"].font = styles["plain"]

        sheet["C3"] = "CLIENT"
        sheet["C3"].font = styles["bold"]

        client_labels = (
            "Nom :",
            "Adresse de livraison :",
            "Code postal et ville :",
            "Contact :",
            "Adresse mail :",
            "Telephone :",
            "N° SIRET :",
            "N° TVA intracommunautaire :",
        )

        for offset, label in enumerate(client_labels, start=4):

            sheet[f"C{offset}"] = label
            sheet[f"C{offset}"].font = styles["small"]

        sheet["D4"] = order.get("client", "")
        sheet["D4"].font = styles["plain"]

        is_proforma = bool(order.get("proforma_number"))

        if is_proforma:

            number_label = "N° de facture pro forma :"
            object_label = "Facture pro forma"

        else:

            number_label = "N° de bon de commande :"
            object_label = "Bon de commande"

        rows = (
            (number_label, number),
            ("Date :", order.get("created", "")),
            ("Objet :", object_label),
            (
                "Reglement :",
                order.get("note", ""),
            ),
        )

        for offset, (label, value) in enumerate(rows, start=3):

            sheet[f"E{offset}"] = label
            sheet[f"E{offset}"].font = styles["bold"]
            sheet[f"F{offset}"] = value
            sheet[f"F{offset}"].font = styles["plain"]

    #
    # --------------------------------------------------
    # Tableau des articles

    def _write_table(
        self,
        sheet,
        start: int,
        lines: List[Dict[str, Any]],
        styles: Dict[str, Any],
        blank_rows: int,
    ) -> int:

        from openpyxl.styles import Alignment
        from openpyxl.utils import get_column_letter

        for index, header in enumerate(
            self.HEADERS,
            start=1,
        ):

            cell = sheet.cell(row=start, column=index)
            cell.value = header
            cell.font = styles["bold"]
            cell.fill = styles["fill"]
            cell.border = styles["border"]
            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
                wrap_text=True,
            )

        sheet.row_dimensions[start].height = 28

        for index, width in enumerate(
            self.HEADER_WIDTHS,
            start=1,
        ):

            letter = get_column_letter(index)

            current = (
                sheet.column_dimensions[letter].width or 0
            )

            if width > current:

                sheet.column_dimensions[letter].width = width

        row = start + 1

        for line in lines:

            self._write_line(sheet, row, line, styles)

            row += 1

        #
        # Lignes vides pour completer a la main. La formule de
        # total reste en place : le classeur calcule des qu'une
        # quantite est saisie.
        #
        for _ in range(blank_rows):

            self._write_line(sheet, row, {}, styles)

            row += 1

        return row

    def _write_line(
        self,
        sheet,
        row: int,
        line: Dict[str, Any],
        styles: Dict[str, Any],
    ) -> None:

        quantity = self._number(line.get("quantity"))

        price = self._number(line.get("price"))

        discount = self._number(line.get("discount"))

        total = quantity * price

        if discount:

            total *= 1 - discount / 100

        values = (
            line.get("name", "") or line.get("reference", ""),
            line.get("ean", ""),
            line.get("quantity", "") or "",
            line.get("offers", "") or "",
            line.get("price", "") or "",
            None,
        )

        for index, value in enumerate(values, start=1):

            cell = sheet.cell(row=row, column=index)
            cell.value = value
            cell.font = styles["plain"]
            cell.border = styles["border"]

        #
        # Total de la ligne : une formule, comme dans les
        # documents d'origine. La cellule reste vide tant qu'aucune
        # quantite n'est saisie, pour ne pas afficher une colonne
        # de zeros.
        #
        total_cell = sheet.cell(row=row, column=6)
        total_cell.value = (
            f'=IF(N(C{row})=0,"",C{row}*E{row})'
        )
        total_cell.font = styles["plain"]
        total_cell.border = styles["border"]

    def _write_totals(
        self,
        sheet,
        row: int,
        order: Dict[str, Any],
        first_line: int,
        last_line: int,
        styles: Dict[str, Any],
    ) -> int:

        from openpyxl.styles import Alignment

        sub = row
        vat = row + 1
        port = row + 3

        entries = (
            (
                sub,
                "Sous-total",
                f"=SUM(F{first_line}:F{last_line})",
                False,
            ),
            (
                vat,
                "Taux de T.V.A.",
                (
                    order["vat_rate"] / 100
                    if order.get("vat_rate") is not None
                    else None
                ),
                False,
            ),
            (
                vat + 1,
                "T.V.A.",
                f'=IF(F{vat}="","",F{sub}*F{vat})',
                False,
            ),
            (port, "Frais de port", 0, False),
            (
                port + 1,
                "Total",
                f'=IF(F{vat}="","",F{sub}+F{vat + 1}+F{port})',
                True,
            ),
        )

        for index, label, value, strong in entries:

            label_cell = sheet.cell(row=index, column=5)
            label_cell.value = label
            label_cell.font = (
                styles["bold"] if strong else styles["plain"]
            )
            label_cell.alignment = Alignment(horizontal="right")

            value_cell = sheet.cell(row=index, column=6)
            value_cell.value = value
            value_cell.font = (
                styles["bold"] if strong else styles["plain"]
            )
            value_cell.border = styles["border"]

            if label == "Taux de T.V.A.":

                value_cell.number_format = "0%"

            else:

                value_cell.number_format = (
                    '#,##0.00 "EUR"'
                )

        return port + 2

    #
    # --------------------------------------------------
    # Mentions legales et pied de page

    def _write_legal(
        self,
        sheet,
        row: int,
        styles: Dict[str, Any],
    ) -> int:

        from openpyxl.styles import Alignment

        sheet.merge_cells(
            start_row=row,
            start_column=1,
            end_row=row,
            end_column=len(self.HEADERS),
        )

        heading = sheet.cell(row=row, column=1)
        heading.value = (
            "CONDITIONS GENERALES ET MENTIONS LEGALES"
        )
        heading.font = styles["legal_title"]
        heading.alignment = Alignment(horizontal="center")

        sheet.row_dimensions[row].height = 16

        body_row = row + 1

        sheet.merge_cells(
            start_row=body_row,
            start_column=1,
            end_row=body_row,
            end_column=len(self.HEADERS),
        )

        body = sheet.cell(row=body_row, column=1)
        body.value = "\n".join(self.LEGAL)
        body.font = styles["legal"]
        body.alignment = Alignment(
            wrap_text=True,
            vertical="top",
            horizontal="justify",
        )

        #
        # Hauteur du bloc : mesuree sur la largeur reelle du
        # tableau. Six colonnes font 102 caracteres a la police
        # courante ; la police 8 points en tient environ 145 par
        # ligne. On donne au bloc la place exacte de son texte,
        # sans rogner une ligne ni laisser un blanc inutile.
        #
        characters = sum(len(part) + 2 for part in self.LEGAL)

        lines = characters // 145 + len(self.LEGAL) * 2 + 4

        sheet.row_dimensions[body_row].height = lines * 10.5

        footer_row = body_row + 1

        sheet.merge_cells(
            start_row=footer_row,
            start_column=1,
            end_row=footer_row,
            end_column=len(self.HEADERS),
        )

        footer = sheet.cell(row=footer_row, column=1)
        footer.value = (
            "Coordonnees bancaires : IBAN ______________  /  "
            "BIC ______________          Tout reglement "
            "vaut acceptation des conditions ci-dessus."
        )
        footer.font = styles["legal"]
        footer.alignment = Alignment(horizontal="center")

        return footer_row

    def _write_page_setup(self, sheet, last_row: int) -> None:

        sheet.print_area = (
            f"A1:F{last_row}"
        )
        sheet.page_setup.orientation = "portrait"
        sheet.page_setup.paperSize = sheet.PAPERSIZE_A4
        sheet.page_setup.fitToWidth = 1
        sheet.page_setup.fitToHeight = 1
        sheet.sheet_properties.pageSetUpPr.fitToPage = True
        sheet.page_margins.left = 0.4
        sheet.page_margins.right = 0.4
        sheet.page_margins.top = 0.4
        sheet.page_margins.bottom = 0.4

    #
    # --------------------------------------------------
    # Ecriture du fichier

    def build(
        self,
        order: Dict[str, Any],
        folder: str = "",
        filename: str = "",
        blank_rows: int = 0,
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

        styles = self._styles()

        workbook = openpyxl.Workbook()

        sheet = workbook.active

        sheet.title = "Document"

        sheet.sheet_view.showGridLines = False

        self._write_identity(
            sheet, order, company, title, number, styles
        )

        table_start = 16

        row = self._write_table(
            sheet,
            table_start,
            order.get("lines", []),
            styles,
            blank_rows,
        )

        row = self._write_totals(
            sheet,
            row + 1,
            order,
            table_start + 1,
            table_start + len(order.get("lines", [])),
            styles,
        )

        last_row = self._write_legal(sheet, row + 1, styles)

        self._write_page_setup(sheet, last_row)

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

        is_proforma = kind == "proforma"

        order: Dict[str, Any] = {
            "number": "CMD-AAAA-0000",
            "supplier": "",
            "client": "",
            "created": date.today().isoformat(),
            "lines": [],
            "note": "",
            "total_ht": 0.0,
            "total_vat": 0.0,
            "total_ttc": 0.0,
            "vat_rate": OrderRegistry().company()["vat_rate"],
        }

        if is_proforma:

            order["proforma_number"] = "PF-AAAA-0000"

            order["number"] = "PF-AAAA-0000"

        label = "facture pro forma" if is_proforma else (
            "bon de commande"
        )

        result = self.build(
            order,
            folder,
            f"MODELE {label} NOVA.xlsx",
            blank_rows=self.BLANK_ROWS,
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
