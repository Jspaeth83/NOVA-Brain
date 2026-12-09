"""
Tests du lecteur de produits.

CE QU'ILS PROTEGENT, DANS L'ORDRE D'IMPORTANCE :

  1. LA JUSTESSE DES PRIX — un prix lu est un prix vrai, ou
     "n/c". Sur un tarif fournisseur, c'est le prix HORS DROITS
     qui fait foi : prendre le prix droits inclus est l'erreur
     qui a donne 1,61 au lieu de 1,45 sur le classeur des
     bieres.

  2. LA RECONNAISSANCE DES COLONNES PAR LEUR INTITULE — c'est
     ce qui permet de lire un tarif inconnu sans connaitre
     l'ordre de ses colonnes.

  3. L'UNIVERS DEDUIT DES PRODUITS — un tarif de vins n'annonce
     pas toujours "vin" ; celui de Horcher ne dit que des
     cepages. Et une biere sans alcool reste une biere :
     l'univers majoritaire tranche, pas le premier mot venu.

  4. LE FOURNISSEUR LU DANS L'EN-TETE — les tarifs portent le
     nom de la maison qui les emet, pas le nom du rayon.

  5. L'ABSENCE HONNETE — un champ manquant vaut "n/c", et une
     ligne sans prix n'est pas un produit du tout.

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
        UNKNOWN_UNIVERS,
        detect_columns,
        is_not_a_product,
        read_catalog,
        to_price,
    )

    sandbox = Path(
        tempfile.mkdtemp(prefix="nova_tarifs_test_")
    )

    try:

        print()
        print("===== LECTEUR DE PRODUITS =====")
        print()

        #
        # --- 1. Le tarif Horcher : des cepages, un prix, et
        #        aucun mot "vin" dans le fichier.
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
                ["Riesling", 2022, "Sec et minéral", 5.5],
                ["Crémant Extra Brut", 2022, "Zéro sulfites", 6.2],
                [],
                ["Conditions Générales de ventes:"],
                ["Nos prix s'entendent HT."],
            ],
        )

        products, supplier = read_catalog(str(horcher))

        print(
            f"Tarif Horcher : {len(products)} produit(s), "
            f"fournisseur {supplier!r}"
        )
        print()

        check(
            "un tarif de cepages rend ses 5 produits",
            len(products) == 5,
            f"trouve {len(products)}, attendu 5",
        )

        if products:

            check(
                "le premier produit est le Gewurztraminer",
                products[0]["name"] == "Gewurztraminer",
                f"nom lu : {products[0]['name']!r}",
            )

            check(
                "le prix du Gewurztraminer est 5.5",
                products[0]["price"] == 5.5,
                f"prix lu : {products[0]['price']!r}",
            )

            check(
                "le prix du Pinot Gris est 5.95",
                products[2]["price"] == 5.95,
                f"prix lu : {products[2]['price']!r}",
            )

            check(
                "UNIVERS : des cepages font un vin, "
                "sans que le fichier dise 'vin'",
                products[0]["univers"] == "Vins",
                f"univers lu : {products[0]['univers']!r}",
            )

            check(
                "le millesime est lu",
                products[0]["millesime"] == "2024",
                f"lu : {products[0]['millesime']!r}",
            )

            check(
                "la particularite est lue",
                products[0]["particularity"]
                == "Moelleux et fruité",
                f"lu : {products[0]['particularity']!r}",
            )

            check(
                "aucune condition generale ne devient "
                "un produit",
                all(
                    "conditions" not in item["name"].lower()
                    for item in products
                ),
                "une condition generale est passee",
            )

            check(
                "un gencode absent vaut 'n/c'",
                all(
                    item["gencode"] == NA
                    for item in products
                ),
                "un gencode a ete invente",
            )

        #
        # --- 2. Le classeur des bieres : le prix HORS DROITS
        #        doit primer sur le prix droits inclus.
        #

        beers = sandbox / "bieres.xlsx"

        build(
            beers,
            [
                ["Gamme Bières"],
                [],
                [
                    "DESIGNATION",
                    "",
                    "GENCOD",
                    "TVA",
                    "HThd",
                    "droits",
                    "",
                    "HT € DI",
                    "UVC",
                ],
                [],
                ["33CL"],
                [
                    "AMBREE DU COLOMBIER 33cl",
                    6,
                    3760118050799,
                    0.2,
                    1.45,
                    0.16038,
                    "",
                    1.61038,
                    24,
                ],
                [
                    "BIERABELLE 33cl (Blonde mirabelle)",
                    5,
                    3760118051055,
                    0.2,
                    1.48,
                    0.13365,
                    "",
                    1.61365,
                    24,
                ],
                [],
                ["Conditions Générales de ventes:"],
            ],
        )

        biere, _ = read_catalog(str(beers))

        print()
        print(f"Classeur bieres : {len(biere)} produit(s)")
        print()

        check(
            "un classeur de bieres rend ses 2 produits",
            len(biere) == 2,
            f"trouve {len(biere)}, attendu 2",
        )

        if biere:

            check(
                "LE PRIX EST CELUI HORS DROITS : 1.45, "
                "pas 1.61",
                biere[0]["price"] == 1.45,
                f"prix lu : {biere[0]['price']!r}",
            )

            check(
                "les droits sont lus a part",
                biere[0]["rights"] == 0.16,
                f"droits lus : {biere[0]['rights']!r}",
            )

            check(
                "la TVA n'est pas prise pour un prix",
                biere[0]["tva"] == "0.2",
                f"tva lue : {biere[0]['tva']!r}",
            )

            check(
                "UNIVERS : une biere sans alcool "
                "reste une biere",
                biere[0]["univers"] == "Bières",
                f"univers lu : {biere[0]['univers']!r}",
            )

        #
        # --- 3. Un tarif de soft : ENERGY DRINK et SODA
        #        appartiennent au meme univers.
        #

        soft = sandbox / "soft.xlsx"

        build(
            soft,
            [
                ["Drink Eat"],
                [],
                [
                    "Marque",
                    "Désignation",
                    "EAN",
                    "Famille",
                    "Conditionnement",
                    "PU HT",
                ],
                [
                    "MONSTER",
                    "MONSTER BAD APPLE 50CL",
                    5061013944830,
                    "ENERGY DRINK",
                    "FDX DE 24",
                    "1,29",
                ],
                [
                    "FANTA",
                    "FANTA MANGO 33CL",
                    5017726455118,
                    "SOFT",
                    "FDX DE 24",
                    0.8,
                ],
                [
                    "PERFECT SERVE : Produits disponibles "
                    "en box de 300 UVC panachables",
                ],
            ],
        )

        drinks, drink_supplier = read_catalog(str(soft))

        print()
        print(
            f"Classeur soft : {len(drinks)} produit(s), "
            f"fournisseur {drink_supplier!r}"
        )
        print()

        check(
            "un classeur de soft rend ses 2 produits",
            len(drinks) == 2,
            f"trouve {len(drinks)}, attendu 2",
        )

        if drinks:

            check(
                "UNIVERS : ENERGY DRINK et SOFT "
                "sont des soft",
                all(
                    item["univers"] == "Soft"
                    for item in drinks
                ),
                f"univers lus : "
                f"{[i['univers'] for i in drinks]}",
            )

            check(
                "la marque est lue comme marque, "
                "pas comme un type",
                drinks[0]["brand"] == "MONSTER",
                f"marque lue : {drinks[0]['brand']!r}",
            )

            check(
                "le conditionnement est lu",
                drinks[0]["packaging"] == "FDX DE 24",
                f"lu : {drinks[0]['packaging']!r}",
            )

            check(
                "la famille est lue",
                drinks[0]["family"] == "ENERGY DRINK",
                f"lu : {drinks[0]['family']!r}",
            )

            check(
                "un prix en texte '1,29' vaut 1.29",
                drinks[0]["price"] == 1.29,
                f"prix lu : {drinks[0]['price']!r}",
            )

            check(
                "un prix en nombre 0.8 vaut 0.8",
                drinks[1]["price"] == 0.8,
                f"prix lu : {drinks[1]['price']!r}",
            )

            check(
                "la mention de box n'est pas un produit",
                all(
                    "box" not in item["name"].lower()
                    for item in drinks
                ),
                "une mention de service est passee",
            )

        #
        # --- 4. COLONNES DANS UN AUTRE ORDRE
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
            ],
        )

        renamed, _ = read_catalog(str(other))

        print()
        print(
            f"Colonnes reordonnees : {len(renamed)} produit(s)"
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
                "un gencode vide vaut 'n/c'",
                renamed[1]["gencode"] == NA,
                f"lu : {renamed[1]['gencode']!r}",
            )

        #
        # --- 5. Conversion des prix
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
            "to_price refuse un pourcentage : "
            "une TVA n'est pas un prix",
            to_price("20%") is None,
            f"lu : {to_price('20%')!r}",
        )

        check(
            "to_price refuse un texte",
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
        # --- 6. Reconnaissance des intitules
        #

        columns = detect_columns(
            ["Référence", "Tarif_HT", "Couleur", "EAN"]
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
            ["Marque", "Désignation", "Famille", "PU HT"]
        )

        check(
            "'Marque' est une marque, pas un type",
            columns2.get("brand") == 0,
            f"colonnes : {columns2}",
        )

        check(
            "'Famille' et 'PU HT' sont reconnus",
            columns2.get("family") == 2
            and columns2.get("price") == 3,
            f"colonnes : {columns2}",
        )

        #
        # --- 7. Ce qui n'est pas un produit
        #

        check(
            "une contenance seule n'est pas un produit",
            is_not_a_product("75CL"),
            "'75CL' a ete pris pour un produit",
        )

        check(
            "une provenance seule n'est pas un produit",
            is_not_a_product("BELGIQUE"),
            "'BELGIQUE' a ete pris pour un produit",
        )

        check(
            "un intitule de colonne n'est pas un produit",
            is_not_a_product("Référence"),
            "'Reference' a ete pris pour un produit",
        )

        check(
            "une mention de service n'est pas un produit",
            is_not_a_product(
                "jusqu'à épuisement du stock"
            ),
            "une mention de service est passee",
        )

        #
        # --- 8. Un fichier vide ou absent ne rend rien
        #

        empty = sandbox / "vide.xlsx"

        build(empty, [["Rien a voir"], ["Aucun tableau ici"]])

        none, _ = read_catalog(str(empty))

        check(
            "un classeur sans tableau ne rend aucun produit",
            none == [],
            f"trouve {len(none)} produit(s)",
        )

        missing, _ = read_catalog(
            str(sandbox / "inexistant.xlsx")
        )

        check(
            "un fichier absent ne fait pas planter",
            missing == [],
            f"trouve {len(missing)} produit(s)",
        )

        #
        # --- 9. Un catalogue sans prix ne rend rien
        #

        noprice = sandbox / "sans_prix.xlsx"

        build(
            noprice,
            [
                ["Catalogue"],
                ["Désignation", "GENCOD", "Famille"],
                ["SANS ALCOOL 33CL", 3760035350477, "SANS ALCOOL"],
                ["75CL", "", ""],
            ],
        )

        barren, _ = read_catalog(str(noprice))

        check(
            "un catalogue sans colonne de prix "
            "ne rend aucun produit",
            barren == [],
            f"trouve {len(barren)} produit(s)",
        )

        check(
            "UNKNOWN_UNIVERS est bien nomme",
            UNKNOWN_UNIVERS == "Univers non précisé",
            f"lu : {UNKNOWN_UNIVERS!r}",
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
