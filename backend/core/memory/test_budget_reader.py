"""
Tests du lecteur de pilotage.

CE QU'ILS VERROUILLENT, ET POURQUOI :

le classeur de l'utilisateur a produit un chiffre d'affaires de
74 268 018 738 691 euros. La cause : il contient PLUSIEURS FOIS
la meme information — douze onglets mensuels, une synthese, une
analyse croisee — et chaque onglet porte en plus une ligne
"Total" qui vaut le mois entier.

Ces tests fabriquent un classeur de la meme forme et exigent :

  1. que les lignes de total ne soient JAMAIS comptees ;
  2. qu'une seule feuille soit lue pour les ventes ;
  3. que "Commission (%)" ne soit PAS prise pour un montant ;
  4. que la perception soit lue ligne a ligne, pas supposee ;
  5. que le taux reel par fournisseur soit juste.

LANCEMENT, depuis la racine du projet :

    python backend/core/memory/test_budget_reader.py

Le fichier fabrique son propre classeur dans un dossier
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


def build_workbook(path: Path) -> None:

    """
    Un classeur de pilotage : une synthese, deux mois, et une
    feuille inutilisee. Chaque mois porte sa ligne Total.
    """

    import openpyxl

    workbook = openpyxl.Workbook()

    # --- la synthese
    sheet = workbook.active
    sheet.title = "Commissions sur CA par fourniss"
    sheet.append(
        [
            "Mois",
            "Date de commande",
            "Client",
            "Fournisseur",
            "CA brut (€)",
            "Commission (%)",
            "Commission (€)",
        ]
    )

    rows = (
        ("2026-01", "HYPER U PONTARLIER", "GSA", 1000.0, 0.08, 80.0),
        ("2026-01", "LECLERC CERNAY", "GSA", 500.0, 0.05, 25.0),
        ("2026-02", "HOTEL DE LA POSTE", "Ducrot", 800.0, 0.15, 120.0),
        ("2026-02", "SUPER U PFASTATT", "GSA", -18.0, 0.08, -1.44),
    )

    for month, client, supplier, revenue, rate, commission in rows:

        sheet.append(
            [month, month, client, supplier, revenue, rate, commission]
        )

    # --- le mois en cours, avec la colonne de perception
    current = workbook.create_sheet("Decembre 2026")
    current.append(
        [
            "Mois",
            "Date de commande",
            "Client",
            "Fournisseur",
            "CA brut (€)",
            "Commission (%)",
            "Commission manuelle (€)",
            "Commission (€)",
            "Commissions Payées",
        ]
    )
    current.append(
        [
            "2026-12",
            "2026-12-01",
            "HYPER U PONTARLIER",
            "GSA",
            1000.0,
            0.08,
            "",
            80.0,
            1,
        ]
    )
    current.append(
        [
            "2026-12",
            "2026-12-05",
            "LECLERC BLOTZHEIM",
            "Horcher",
            700.8,
            0.10,
            "",
            70.08,
            "",
        ]
    )
    current.append(
        [
            "2026-12",
            "2026-12-08",
            "SUPER U MARCKOLSHEIM",
            "Horcher",
            1005.6,
            0.10,
            5.0,
            100.56,
            "",
        ]
    )
    # la ligne de total du mois
    current.append(
        [
            "Total",
            "",
            "",
            "Total",
            2706.4,
            0.09,
            "",
            250.64,
            "",
        ]
    )

    # --- un mois anterieur, avec sa ligne Total aussi
    other = workbook.create_sheet("Novembre 2026")
    other.append(
        [
            "Mois",
            "Date de commande",
            "Client",
            "Fournisseur",
            "CA brut (€)",
            "Commission (%)",
            "Commission (€)",
            "Commissions Payées",
        ]
    )
    other.append(
        [
            "2026-11",
            "2026-11-05",
            "LECLERC BELFORT",
            "GSA",
            300.0,
            0.08,
            24.0,
            1,
        ]
    )
    other.append(
        ["Total", "", "", "Total", 300.0, 0.08, 24.0, ""]
    )

    # --- une feuille a ignorer
    ignored = workbook.create_sheet("Rapprochement bancaire")
    ignored.append(["Client", "Fournisseur", "CA brut (€)"])
    ignored.append(["FAUX CLIENT", "FAUX FOURNISSEUR", 999999.0])

    workbook.save(str(path))


def run():

    from backend.core.memory.budget_reader import (
        profitability,
        read_budget,
    )

    sandbox = Path(
        tempfile.mkdtemp(prefix="nova_budget_test_")
    )

    try:

        print()
        print("===== LECTEUR DE PILOTAGE =====")
        print()

        book = sandbox / "budget.xlsx"

        build_workbook(book)

        report = read_budget(str(book))

        print(
            f"feuille lue : {report['sheet']!r} | "
            f"lignes : {report['count']}"
        )
        print(
            f"CA : {report['revenue']} | "
            f"commissions : {report['commission']} | "
            f"reste : {report['unpaid']}"
        )
        print()

        #
        # 1. Une seule source : la synthese, avec ses 4 lignes.
        #

        check(
            "les ventes viennent d'UNE seule feuille",
            report["sheet"]
            == "Commissions sur CA par fourniss",
            f"lu : {report['sheet']!r}",
        )

        check(
            "les 4 lignes de la synthese sont lues",
            report["count"] == 4,
            f"trouve {report['count']}, attendu 4",
        )

        #
        # 2. LE PIEGE : les lignes Total ne comptent pas.
        #

        check(
            "les lignes de total sont ECARTEES",
            report["revenue"] == 2282.0,
            f"CA lu : {report['revenue']}, attendu 2282 "
            "(1000 + 500 + 800 - 18)",
        )

        #
        # 3. La commission : le taux n'est pas un montant.
        #

        check(
            "le TAUX n'est pas compte comme un montant",
            report["commission"] == 223.56,
            f"commissions lues : {report['commission']}, "
            "attendu 223,56 (80 + 25 + 120 - 1,44)",
        )

        #
        # 4. L'avoir garde son signe.
        #

        check(
            "un avoir garde son signe",
            report["negatives"] == 1,
            f"trouve {report['negatives']}, attendu 1",
        )

        #
        # 5. La perception est LUE.
        #

        check(
            "la feuille du mois porte sa perception",
            "Decembre 2026" in report["months"],
            f"mois lus : {list(report['months'])}",
        )

        if "Decembre 2026" in report["months"]:

            entry = report["months"]["Decembre 2026"]

            check(
                "le percu est lu ligne a ligne",
                abs(entry["paid"] - 80.0) < 0.01,
                f"percu : {entry['paid']}, attendu 80",
            )

            check(
                "le reste a percevoir est lu, "
                "commission manuelle comprise",
                abs(entry["unpaid"] - 175.64) < 0.01,
                f"non percu : {entry['unpaid']}, "
                "attendu 175,64 (70,08 + 105,56)",
            )

        check(
            "le reste a percevoir du rapport suit le mois",
            abs(report["unpaid"] - 175.64) < 0.01,
            f"lu : {report['unpaid']}, attendu 175,64",
        )

        #
        # 6. La feuille du rapprochement est ignoree.
        #

        check(
            "le rapprochement bancaire n'est pas lu",
            all(
                item["revenue"] != 999999.0
                for item in report["sales"]
            ),
            "une ligne du rapprochement est passee",
        )

        #
        # 7. La rentabilite par fournisseur.
        #

        rows = profitability(report)

        by_name = {
            row["supplier"]: row for row in rows
        }

        check(
            "la rentabilite couvre les deux fournisseurs",
            set(by_name) == {"GSA", "Ducrot"},
            f"fournisseurs lus : {sorted(by_name)}",
        )

        if "Ducrot" in by_name:

            check(
                "le TAUX REEL du petit fournisseur est juste",
                abs(by_name["Ducrot"]["rate"] - 15.0) < 0.01,
                f"taux lu : {by_name['Ducrot']['rate']}, "
                "attendu 15 (120 / 800)",
            )

        if "GSA" in by_name:

            check(
                "le fort volume paie un taux plus bas",
                by_name["GSA"]["rate"]
                < by_name["Ducrot"]["rate"],
                f"GSA {by_name['GSA']['rate']} vs "
                f"Ducrot {by_name['Ducrot']['rate']}",
            )

        #
        # 8. Robustesse
        #

        empty = read_budget(str(sandbox / "inexistant.xlsx"))

        check(
            "un fichier absent ne fait pas planter",
            empty["count"] == 0,
            f"lu : {empty['count']}",
        )

        missing = read_budget(__file__)

        check(
            "un format non reconnu rend une liste vide",
            missing["count"] == 0,
            f"lu : {missing['count']}",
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
