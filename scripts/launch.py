#!/usr/bin/env python3
"""
Lanceur NOVA.

Deux modes :

  python scripts/launch.py          -> backend + application Tauri
  python scripts/launch.py --web    -> backend + interface web seule

Le mode --web est celui du travail quotidien : il ne demande ni
Rust ni Tauri, il ouvre simplement l'interface dans le navigateur
sur http://localhost:5173.

Le backend est arrete proprement quand on ferme l'interface.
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


def frontend_installed(root):

    """Le dossier frontend/node_modules existe-t-il ?"""

    return os.path.isdir(
        os.path.join(root, "frontend", "node_modules")
    )


def main():

    web_only = "--web" in sys.argv

    root = project_root()

    os.chdir(root)

    env = os.environ.copy()

    existing = env.get("PYTHONPATH", "")

    env["PYTHONPATH"] = (
        root + os.pathsep + existing
        if existing
        else root
    )

    if not frontend_installed(root):

        print(
            "Les dependances de l'interface ne sont pas "
            "installees."
        )

        print("Lance d'abord :")

        print("  cd frontend")

        print("  npm install")

        print("  cd ..")

        return 1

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

            print("Lance-le a la main pour voir l'erreur :")

            print(
                "  python -m uvicorn " + ASGI_APP
                + " --host 127.0.0.1 --port 8000"
            )

            backend.terminate()

            return 1

        print("Backend pret.")

        if web_only:

            print(
                "Ouverture de l'interface sur "
                "http://localhost:5173"
            )

            return subprocess.call(
                [
                    "npm",
                    "--prefix",
                    "frontend",
                    "run",
                    "dev",
                ],
                cwd=root,
                shell=True,
            )

        print("Ouverture de l'application...")

        return subprocess.call(
            [
                "npm",
                "--prefix",
                "frontend",
                "run",
                "tauri",
                "dev",
            ],
            cwd=root,
            shell=True,
        )

    finally:

        backend.terminate()

        try:

            backend.wait(timeout=10)

        except subprocess.TimeoutExpired:

            backend.kill()


if __name__ == "__main__":

    raise SystemExit(main())
