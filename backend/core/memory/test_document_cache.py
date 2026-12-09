"""
Tests du cache par document.

CE QU'ILS PROTEGENT, DANS L'ORDRE D'IMPORTANCE :

  1. LA JUSTESSE — une analyse cache chaud doit produire
     exactement les memes chiffres qu'une analyse cache froid.
     C'est la priorite absolue du logiciel : un cache qui va
     plus vite mais qui deroge a un chiffre est un bug, pas une
     optimisation.

  2. LE GAIN — un import ne doit relire QUE le document
     importe. C'est l'objet meme du chantier.

  3. LE SIGNAL — un fichier modifie sans changer de nom doit
     etre relu. C'est le piege classique d'un cache par chemin :
     remplacer un tarif ne doit pas laisser les anciens prix.

LANCEMENT, depuis la racine du projet :

    python backend/core/memory/test_document_cache.py

Le fichier est autonome : il fabrique ses propres documents
Excel dans un dossier temporaire, sans toucher aux donnees de
l'utilisateur.
"""

import json
import shutil
import sys
import tempfile
from pathlib import Path


#
# Le projet s'importe depuis sa racine.
#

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


def build_workbook(path: Path, rows) -> None:

    """Un classeur de ventes minimal : en-tete + lignes."""

    import openpyxl

    workbook = openpyxl.Workbook()

    sheet = workbook.active

    sheet.title = "Ventes"

    sheet.append(
        [
            "Client",
            "Fournisseur",
            "CA",
            "Commission",
            "Periode",
        ]
    )

    for row in rows:

        sheet.append(list(row))

    workbook.save(str(path))


def fingerprint_of(memory) -> str:

    """
    Empreinte des chiffres qui comptent : ventes, CA,
    commission, et le detail des lignes. Deux analyses qui
    donnent la meme chaine sont identiques, au centime pres.
    """

    lines = sorted(
        "|".join(
            [
                str(sale.client),
                str(sale.supplier),
                f"{sale.revenue:.2f}",
                f"{sale.commission:.2f}",
                str(sale.period),
                str(sale.source_document),
            ]
        )
        for sale in memory.sales
    )

    return json.dumps(
        {
            "sales": len(memory.sales),
            "revenue": f"{memory.total_revenue:.2f}",
            "commission": (
                f"{memory.total_commission:.2f}"
            ),
            "products": sorted(
                f"{item.get('supplier')}::{item.get('name')}"
                for item in memory.products
            ),
            "clients": sorted(
                item.get("name", "")
                for item in memory.clients
            ),
            "suppliers": sorted(
                item.get("name", "")
                for item in memory.suppliers
            ),
            "lines": lines,
        },
        ensure_ascii=False,
        indent=1,
    )


#
# --------------------------------------------------
# Environnement de test


def run():

    from backend.core.memory.document_cache import (
        DocumentCache,
    )

    from backend.core.memory.universal_memory_builder_v3 import (
        UniversalMemoryBuilderV3,
    )

    from backend.core.storage.app_paths import (
        AppPaths,
    )

    from backend.core.storage.workspace import (
        Workspace,
    )

    sandbox = Path(
        tempfile.mkdtemp(prefix="nova_cache_test_")
    )

    documents = sandbox / "documents"

    documents.mkdir(
        parents=True,
        exist_ok=True,
    )

    try:

        #
        # On force l'espace de travail vers le dossier
        # temporaire : aucune donnee reelle n'est touchee.
        #

        paths = AppPaths()

        paths.root = sandbox

        paths.documents = lambda: documents

        paths.config = lambda: (
            sandbox / "config"
        )

        paths.config_file = lambda name: (
            sandbox / "config" / name
        )

        paths.initialize = lambda: None

        workspace = Workspace()

        workspace.paths = paths

        Workspace._instance = workspace

        print()
        print(
            "===== CACHE PAR DOCUMENT ====="
        )
        print()
        print(f"Bac a sable : {sandbox}")
        print()

        #
        # Trois documents, dont deux partagent un client
        # ecrit de deux facons : c'est ce qui declenche une
        # fusion, donc ce qui teste la justesse sous cache.
        #

        build_workbook(
            documents / "ventes_a.xlsx",
            [
                ("BISTRO CHOPIN", "GSA", 120.0, 12.0, "2026-01"),
                ("LE COMPTOIR", "GSA", 80.0, 8.0, "2026-01"),
            ],
        )

        build_workbook(
            documents / "ventes_b.xlsx",
            [
                ("BISTRO CHOPIN", "MARCEAU", 200.0, 20.0, "2026-02"),
                ("CAFE DU PORT", "GSA", 60.0, 6.0, "2026-02"),
            ],
        )

        build_workbook(
            documents / "ventes_c.xlsx",
            [
                ("LE COMPTOIR", "MARCEAU", 150.0, 15.0, "2026-03"),
            ],
        )

        DocumentCache.clear()

        #
        # --- 1. Analyse cache FROID
        #

        builder = UniversalMemoryBuilderV3(
            str(documents)
        )

        cold = builder.build()

        cold_fp = fingerprint_of(cold)

        cold_reread = builder.reader.reread

        print()
        print(f"Cache froid : relus={cold_reread}")
        print()

        check(
            "cache froid : les 3 documents sont relus",
            cold_reread == 3,
            f"relus={cold_reread}, attendu 3",
        )

        check(
            "cache froid : les ventes sont comptees",
            len(cold.sales) == 5,
            f"ventes={len(cold.sales)}, attendu 5",
        )

        expected_total = 120 + 80 + 200 + 60 + 150

        check(
            "cache froid : le CA total est juste",
            abs(cold.total_revenue - expected_total) < 0.01,
            f"CA={cold.total_revenue}, attendu {expected_total}",
        )

        #
        # --- 2. Analyse cache CHAUD
        #

        builder2 = UniversalMemoryBuilderV3(
            str(documents)
        )

        warm = builder2.build()

        warm_fp = fingerprint_of(warm)

        print(
            f"Cache chaud : relus={builder2.reader.reread}"
            f" | servis par le cache="
            f"{builder2.reader.used_cache}"
        )
        print()

        check(
            "cache chaud : AUCUN document relu",
            builder2.reader.reread == 0,
            f"relus={builder2.reader.reread}, attendu 0",
        )

        check(
            "cache chaud : les documents viennent du cache",
            builder2.reader.used_cache == 3,
            f"cache={builder2.reader.used_cache}, attendu 3",
        )

        check(
            "JUSTESSE : les chiffres sont IDENTIQUES "
            "cache froid / cache chaud",
            cold_fp == warm_fp,
            "Les deux analyses divergent.",
        )

        if cold_fp != warm_fp:

            print()
            print("--- cache froid ---")
            print(cold_fp)
            print("--- cache chaud ---")
            print(warm_fp)

        #
        # --- 3. Un document nouveau ne fait relire que lui
        #

        build_workbook(
            documents / "ventes_d.xlsx",
            [
                ("CAFE DU PORT", "GSA", 40.0, 4.0, "2026-04"),
            ],
        )

        builder3 = UniversalMemoryBuilderV3(
            str(documents)
        )

        after_import = builder3.build()

        print(
            f"Apres un import : relus="
            f"{builder3.reader.reread}"
            f" | servis par le cache="
            f"{builder3.reader.used_cache}"
        )
        print()

        check(
            "un import ne relit QUE le nouveau document",
            builder3.reader.reread == 1,
            f"relus={builder3.reader.reread}, attendu 1",
        )

        check(
            "un import sert les 3 autres depuis le cache",
            builder3.reader.used_cache == 3,
            f"cache={builder3.reader.used_cache}, attendu 3",
        )

        check(
            "un import n'est pas perdu : il est compte",
            abs(
                after_import.total_revenue
                - (expected_total + 40)
            ) < 0.01,
            f"CA={after_import.total_revenue}, "
            f"attendu {expected_total + 40}",
        )

        #
        # --- 4. Un fichier MODIFIE sans changer de nom
        #

        build_workbook(
            documents / "ventes_a.xlsx",
            [
                ("BISTRO CHOPIN", "GSA", 500.0, 50.0, "2026-01"),
            ],
        )

        builder4 = UniversalMemoryBuilderV3(
            str(documents)
        )

        after_edit = builder4.build()

        print(
            f"Apres modification : relus="
            f"{builder4.reader.reread}"
            f" | servis par le cache="
            f"{builder4.reader.used_cache}"
        )
        print()

        check(
            "un fichier modifie est relu, et lui seul",
            builder4.reader.reread == 1,
            f"relus={builder4.reader.reread}, attendu 1",
        )

        restored = (
            expected_total
            + 40
            - 120
            - 80
            + 500
        )

        check(
            "la modification remplace l'ancienne "
            "contribution (pas d'addition)",
            abs(
                after_edit.total_revenue
                - restored
            ) < 0.01,
            f"CA={after_edit.total_revenue}, "
            f"attendu {restored}",
        )

        #
        # --- 5. Le cache survit au redemarrage du logiciel
        #

        DocumentCache._loaded = False

        DocumentCache._entries = None

        builder5 = UniversalMemoryBuilderV3(
            str(documents)
        )

        after_reload = builder5.build()

        check(
            "le cache relit le fichier sur disque "
            "(survit au redemarrage)",
            builder5.reader.reread == 0,
            f"relus={builder5.reader.reread}, attendu 0",
        )

        check(
            "JUSTESSE apres redemarrage : "
            "chiffres identiques au cache chaud",
            fingerprint_of(after_reload)
            == fingerprint_of(after_edit),
            "Les chiffres ont bouge apres "
            "relecture du cache.",
        )

        #
        # --- 6. Un cache d'une autre version est ignore
        #

        cache_file = paths.config_file(
            DocumentCache.FILE_NAME
        )

        payload = json.loads(
            cache_file.read_text(encoding="utf-8")
        )

        payload["version"] = 999

        cache_file.write_text(
            json.dumps(payload, ensure_ascii=False),
            encoding="utf-8",
        )

        DocumentCache._loaded = False

        DocumentCache._entries = None

        builder6 = UniversalMemoryBuilderV3(
            str(documents)
        )

        builder6.build()

        check(
            "un cache d'une autre version est ignore "
            "(tout est relu)",
            builder6.reader.reread == 4,
            f"relus={builder6.reader.reread}, attendu 4",
        )

        #
        # --- 7. Les documents disparus sortent du cache
        #

        DocumentCache.clear()

        DocumentCache._loaded = False

        DocumentCache._entries = None

        builder7 = UniversalMemoryBuilderV3(
            str(documents)
        )

        builder7.build()

        cached_after = DocumentCache.state()[
            "cached_documents"
        ]

        (documents / "ventes_d.xlsx").unlink()

        builder8 = UniversalMemoryBuilderV3(
            str(documents)
        )

        builder8.build()

        cached_after_delete = DocumentCache.state()[
            "cached_documents"
        ]

        check(
            "un document supprime sort du cache",
            cached_after == 4
            and cached_after_delete == 3,
            f"avant={cached_after}, "
            f"apres={cached_after_delete}",
        )

    finally:

        shutil.rmtree(sandbox, ignore_errors=True)

        Workspace.reset()

    print()

    if FAILURES:

        print(
            f"{len(FAILURES)} test(s) en echec :"
        )

        for item in FAILURES:

            print(f"  - {item}")

        print()

        return 1

    print("Tous les tests passent.")
    print()

    return 0


if __name__ == "__main__":

    sys.exit(run())
