#!/usr/bin/env python3
"""
Lanceur NOVA.

Demarre le backend en arriere-plan, attend qu'il reponde sur
/health, puis ouvre l'application. Si le backend ne repond pas,
le script le dit et s'arrete au lieu de laisser une fenetre vide.

NOTE : le script peut etre lance depuis n'importe ou. La racine
du projet est deduite de l'emplacement du fichier, et c'est elle
qui est utilisee comme repertoire de travail ET ajoutee au chemin
de recherche Python, sans quoi le module "backend" reste
introuvable.
"""

import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

BACKEND_HOST = "127.0.0.1"
BACKEND_PORT = 8000
HEALTH = f"http://{BACKEND_HOST}:{BACKEND_PORT}/health"
READY_TIMEOUT = 40


def project_root():

    """
    Racine du projet : le dossier qui contient le dossier
    "backend". scripts/launch.py est a un niveau en dessous.
    """

    here = os.path.dirname(os.path.abspath(__file__))

    candidate = os.path.dirname(here)

    if os.path.isdir(os.path.join(candidate, "backend")):

        return candidate

    return here


def wait_for_backend(timeout=READY_TIMEOUT):

    """Attend que le backend accepte les requetes."""

    deadline = time.time() + timeout

    while time.time() < deadline:

        try:

            with urllib.request.urlopen(
                HEALTH, timeout=2
            ) as response:

                if response.status == 200:

                    return True

        except (
            urllib.error.URLError,
            OSError,
        ):

            time.sleep(1)

    return False


def main():

    root = project_root()

    os.chdir(root)

    env = os.environ.copy()

    existing = env.get("PYTHONPATH", "")

    env["PYTHONPATH"] = (
        root + os.pathsep + existing
        if existing
        else root
    )

    print(f"Racine du projet : {root}")

    print("Demarrage du backend NOVA...")

    backend = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "backend.main:app",
            "--host",
            BACKEND_HOST,
            "--port",
            str(BACKEND_PORT),
        ],
        cwd=root,
        env=env,
    )

    try:

        if not wait_for_backend():

            print(
                "Le backend n'a pas repondu en "
                f"{READY_TIMEOUT} secondes."
            )

            print(
                "Verifie qu'il s'installe bien avec : "
                "pip install -r requirements.txt"
            )

            backend.terminate()

            return 1

        print("Backend pret.")

        print("Ouverture de l'application...")

        code = subprocess.call(
            ["npm", "run", "tauri", "dev"],
            cwd=root,
            shell=True,
        )

        return code

    finally:

        backend.terminate()

        try:

            backend.wait(timeout=10)

        except subprocess.TimeoutExpired:

            backend.kill()


if __name__ == "__main__":

    raise SystemExit(main())
