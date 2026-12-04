#!/usr/bin/env python3
"""
Lanceur NOVA.

Demarre le backend en arriere-plan, attend qu'il reponde sur
/health, puis ouvre l'application. Si le backend ne repond pas,
le script le dit et s'arrete au lieu de laisser une fenetre vide.

CHEMIN DE L'API : l'application FastAPI est declaree dans
"backend/api/main.py" sous le nom "app". L'ancien chemin
"backend.main:app" n'existe pas dans ce depot.

RACINE : deduite de l'emplacement du fichier, et posee dans le
repertoire de travail ET dans PYTHONPATH, sans quoi le module
"backend" reste introuvable.
"""

import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

BACKEND_HOST = "127.0.0.1"
BACKEND_PORT = 8000
ASGI_APP = "backend.api.main:app"
HEALTH = f"http://{BACKEND_HOST}:{BACKEND_PORT}/health"
READY_TIMEOUT = 60


def project_root():

    """
    Racine du projet : le dossier qui contient le dossier
    "backend". scripts/launch.py est un niveau en dessous.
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
            ASGI_APP,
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
                "Lance-le a la main pour voir l'erreur :"
            )

            print(
                "  python -m uvicorn " + ASGI_APP
                + " --host 127.0.0.1 --port 8000"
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
