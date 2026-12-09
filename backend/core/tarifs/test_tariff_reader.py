"""
Tests du lecteur de catalogues.

CE QU'ILS PROTEGENT :

  1. LA RECONNAISSANCE DES COLONNES PAR LEUR INTITULE — c'est
     ce qui permet a un tarif inconnu d'etre lu sans qu'on
     connaisse son ordre de colonnes.
  2. LA JUSTESSE DES PRIX — un prix lu est un prix vrai, ou
     "n/c". Jamais un chiffre devine.
  3. LA FIN DU TABLEAU — les conditions generales de vente ne
     doivent jamais produire un vin.
  4. L'ABSENCE HONNETE — un champ manquant vaut "n/c", jamais
     une valeur inventee.

LANCEMENT, depuis la racine du projet :

    python backend/core/tarifs/test_tariff_reader.py

Le fichier fabrique ses propres classeurs dans un dossier
 temporaire. Il ne touche a aucun document de l'utilisateur.
"""

import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

if str(ROOT) not in sys.path:

    sys.path.insert(0, str(ROOT))


FAILURES = []


def check(label: str, condition: bool, detail: str = "") -> None:

    mark = "OK  " if condition else "ECHEC"

    print(f"[{mark}] {label}")

    if not condition:

        FAILURES.append(label)

        if detail:

            print(f"        {detail}")


def build(path, rows) -> None:

    import openpyxl

    workbook = openpyxl.Workbook()

    sheet = workbook.active

    for row in rows:

        sheet.append(list(row))

    workbook.save(str(path))


def run():

    from backend.core.tarifs.tariff_reader import (
        NA,
        ABSENT_COLOR,
        detect_columns,
        read_catalog,
        to_price,
    )

    sandbox = Path(
        tempfile.mkdtemp(prefix="nova_tarifs_test_")
    )

    try:

        print()
        print("===== LECTEUR DE CATALOGUES =====")
        print()

        #
        # --- 1. Un tarif a colonnes nommees, comme le tarif
        #        Horcher de l'utilisateur.
        #

        horcher = sandbox / "horcher.xlsx"

        build(
            horcher,
            [
                ["NOVA by Horcher - Tarif Professionnel 2027"],
                [],
                [
                    "Référence",
                    "Millésime",
                    "Particularité",
                    "Tarif_HT",
                ],
                ["Gewurztraminer", 2024, "Moelleux et fruité", 5.5],
                ["Pinot Gris Vieilli en fût de Rhum", 2022, "Puissant et aromatique", 8.7],
                ["Pinot Gris", 2020, "Doux et fruité", 5.95],
                ["Pinot Noir Vieilli en fût de Chêne", 2025, "Rouge sec", 5.95],
                ["Riesling", 2022, "Sec et minéral", 5.5],
                ["Pinot Blanc Vieilli en fût de chêne", 2023, "Note boisée vanillée", 7.7],
                ["Crémant Extra Brut", 2022, "Zéro sulfites ajoutés - Zéro dosage", 6.2],
                [],
                ["Conditions Générales de ventes:"],
                ["L'ensemble de nos vins répond au cahier des charges des appellations d'origines contrôlées Alsace."],
            ],
        )

        wines = read_catalog(str(horcher))

        print(f"Tarif nomme : {len(wines)} vin(s)")
        print()

        check(
            "un tarif nomme rend ses 7 vins",
            len(wines) == 7,
            f"trouve {len(wines)}, attendu 7",
        )

        if wines:

            check(
                "le premier vin est le Gewurztraminer",
                wines[0]["name"] == "Gewurztraminer",
                f"nom lu : {wines[0]['name']!r}",
            )

            check(
                "le prix du Gewurztraminer est 5.5",
                wines[0]["price"] == 5.5,
                f"prix lu : {wines[0]['price']!r}",
            )

            check(
                "le prix du Pinot Gris est 5.95",
                wines[2]["price"] == 5.95,
                f"prix lu : {wines[2]['price']!r}",
            )

            check(
                "le millesime est lu",
                wines[0]["millesime"] == "2024",
                f"millesime lu : {wines[0]['millesime']!r}",
            )

            check(
                "la particularite est lue",
                wines[0]["particularity"]
                == "Moelleux et fruité",
                f"lu : {wines[0]['particularity']!r}",
            )

            check(
                "aucune ligne de conditions generales "
                "ne devient un vin",
                all(
                    "conditions"
                    not in wine["name"].lower()
                    for wine in wines
                ),
                "une condition generale a ete "
                "prise pour un vin",
            )

            check(
                "une colonne couleur absente vaut "
                "'Couleur non précisée'",
                all(
                    wine["color"] == ABSENT_COLOR
                    for wine in wines
                ),
                "une couleur a ete inventee",
            )

            check(
                "un gencode absent vaut 'n/c'",
                all(
                    wine["gencode"] == NA
                    for wine in wines
                ),
                "un gencode a ete invente",
            )

        #
        # --- 2. Un tarif dont les colonnes sont dans un AUTRE
        #        ordre, avec des prix en texte.
        #

        other = sandbox / "autre.xlsx"

        build(
            other,
            [
                ["Catalogue 2027"],
                [],
                [
                    "Désignation",
                    "Tarif HT",
                    "Couleur",
                    "Région",
                    "EAN",
                    "Millésime",
                    "Contenance",
                ],
                [
                    "Chablis 1er Cru",
                    "12,50 €",
                    "Blanc",
                    "Bourgogne",
                    "3760000000001",
                    "2022",
                    "75cl",
                ],
                [
                    "Irancy",
                    "9.90",
                    "Rouge",
                    "Bourgogne",
                    "",
                    "2021",
                    "75cl",
                ],
                [],
                ["Conditions Générales de vente:"],
                ["Nos prix s'entendent HT, depart Mittelwihr."],
            ],
        )

        renamed = read_catalog(str(other))

        print()
        print(
            "Tarif a colonnes reordonnees : "
            f"{len(renamed)} vin(s)"
        )
        print()

        check(
            "un tarif a l'ordre des colonnes "
            "different est lu",
            len(renamed) == 2,
            f"trouve {len(renamed)}, attendu 2",
        )

        if renamed:

            check(
                "un prix ecrit '12,50 €' vaut 12.5",
                renamed[0]["price"] == 12.5,
                f"prix lu : {renamed[0]['price']!r}",
            )

            check(
                "un prix ecrit '9.90' vaut 9.9",
                renamed[1]["price"] == 9.9,
                f"prix lu : {renamed[1]['price']!r}",
            )

            check(
                "la couleur est lue dans sa colonne",
                renamed[0]["color"] == "Blanc"
                and renamed[1]["color"] == "Rouge",
                f"couleurs : {renamed[0]['color']!r}, "
                f"{renamed[1]['color']!r}",
            )

            check(
                "l'appellation est lue dans sa colonne",
                renamed[0]["appellation"] == "Bourgogne",
                f"lu : {renamed[0]['appellation']!r}",
            )

            check(
                "le gencode present est lu",
                renamed[0]["gencode"]
                == "3760000000001",
                f"lu : {renamed[0]['gencode']!r}",
            )

            check(
                "un gencode vide vaut 'n/c', "
                "pas une case vide",
                renamed[1]["gencode"] == NA,
                f"lu : {renamed[1]['gencode']!r}",
            )

        #
        # --- 3. Conversion des prix
        #

        check(
            "to_price accepte un nombre",
            to_price(5.5) == 5.5,
            f"lu : {to_price(5.5)!r}",
        )

        check(
            "to_price accepte '5,50 €'",
            to_price("5,50 €") == 5.5,
            f"lu : {to_price('5,50 €')!r}",
        )

        check(
            "to_price refuse un texte : "
            "pas de prix devine",
            to_price("selon quantite") is None,
            f"lu : {to_price('selon quantite')!r}",
        )

        check(
            "to_price refuse une cellule vide",
            to_price("") is None
            and to_price(None) is None,
            "une case vide a produit un prix",
        )

        #
        # --- 4. Reconnaissance des intitules
        #

        columns = detect_columns(
            [
                "Référence",
                "Tarif_HT",
                "Couleur",
                "EAN",
            ]
        )

        check(
            "'Tarif_HT' est reconnu comme le prix",
            columns.get("price") == 1,
            f"colonnes : {columns}",
        )

        check(
            "'EAN' est reconnu comme le gencode",
            columns.get("gencode") == 3,
            f"colonnes : {columns}",
        )

        columns2 = detect_columns(
            [
                "Désignation",
                "Prix HT",
                "Millésime",
            ]
        )

        check(
            "'Désignation' et 'Prix HT' sont "
            "reconnus",
            columns2.get("name") == 0
            and columns2.get("price") == 1,
            f"colonnes : {columns2}",
        )

        #
        # --- 5. Un fichier illisible ne rend pas de "faux" vins
        #

        empty = sandbox / "vide.xlsx"

        build(
            empty,
            [["Rien a voir"], ["Aucun tableau ici"]],
        )

        none = read_catalog(str(empty))

        check(
            "un classeur sans tableau ne rend aucun vin",
            none == [],
            f"trouve {len(none)} vin(s)",
        )

        missing = read_catalog(
            str(sandbox / "inexistant.xlsx")
        )

        check(
            "un fichier absent ne fait pas planter",
            missing == [],
            f"trouve {len(missing)} vin(s)",
        )

    finally:

        shutil.rmtree(sandbox, ignore_errors=True)

    print()

    if FAILURES:

        print(f"{len(FAILURES)} test(s) en echec :")

        for item in FAILURES:

            print(f"  - {item}")

        print()

        return 1

    print("Tous les tests passent.")
    print()

    return 0


if __name__ == "__main__":

    sys.exit(run())
