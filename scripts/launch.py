# NOVA - lancement
#
# Une seule commande : npm run nova
#
# Elle lance le backend FastAPI et l'application de bureau.

"""
Lanceur NOVA.

Demarre le backend en arriere-plan, attend qu'il reponde,
puis ouvre l'application. Si le backend tombe, le script le
signale au lieu de laisser une fenetre vide.
"""

import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

BACKEND_HOST = "127.0.0.1"
BACKEND_PORT = 8000
HEALTH = (
    f"http://{BACKEND_HOST}:{BACKEND_PORT}/health"
)
READY_TIMEOUT = 40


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

    root = os.path.dirname(
        os.path.abspath(__file__)
    )

    os.chdir(root)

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
