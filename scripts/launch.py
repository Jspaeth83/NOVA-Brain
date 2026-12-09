#!/usr/bin/env python3
"""
Lanceur NOVA.

Deux modes :

  python scripts/launch.py          -> backend + application Tauri
  python scripts/launch.py --web    -> backend + interface web seule

CE QUI A CHANGE : en mode bureau, le lanceur ne demarre PAS le
backend lui-meme.

POURQUOI : l'application Tauri embarque son propre backend et le
lance au demarrage (voir src-tauri/src/lib.rs). Le lanceur en
demarrait un second sur le meme port : le premier occupait 8000,
le second echouait silencieusement, et l'interface pouvait tomber
sur un serveur a moitie vivant.

Desormais :

  - mode bureau : le lanceur verifie que le backend embarque
    existe, puis lance Tauri, qui fait demarrer le sien ;
  - mode web : le lanceur demarre le backend, comme avant, parce
    qu'il n'y a pas de Tauri pour le faire.

Il verifie aussi que la partie Rust est installee et qu'aucun
backend ne traine d'une session precedente, pour donner un
message clair plutot qu'une erreur de Tauri en anglais.
"""

import os
import shutil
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
    backend. scripts/launch.py est un niveau en dessous.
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


def sidecar_folder(root):

    return os.path.join(
        root, "frontend", "src-tauri", "binaries"
    )


def sidecar_path(root):

    """
    Le backend embarque, tel que Tauri le cherche.

    ON NE PREND PAS LE PREMIER VENU : une copie renommee par
    Windows — "nova-server-x86_64-pc-windows-msvc (1).exe" —
    commence aussi par "nova-server". La prendre pour le backend
    revenait a afficher un nom que Tauri n'utilise pas, et a
    masquer qu'un doublon trainait dans le dossier.

    On ne retient donc qu'un fichier .exe dont le nom porte le
    triplet de la machine, et qui n'est pas une copie numerotee.
    """

    folder = sidecar_folder(root)

    if not os.path.isdir(folder):

        return None

    candidates = []

    for name in sorted(os.listdir(folder)):

        if not name.lower().endswith(".exe"):

            continue

        if not name.startswith("nova-server"):

            continue

        #
        # Une copie numerotee par Windows : "... (1).exe",
        # "... (2).exe". Ce n'est jamais le backend attendu.
        #
        stem = name[:-4]

        if stem.endswith(")") and " (" in stem:

            continue

        candidates.append(name)

    if not candidates:

        return None

    #
    # S'il en reste plusieurs, on prefere celui qui porte le
    # triplet complet : c'est le nom que Tauri resout.
    #
    for name in candidates:

        if "x86_64-pc-windows-msvc" in name:

            return os.path.join(folder, name)

    return os.path.join(folder, candidates[0])


def stray_copies(root):

    """
    Les copies renommees par Windows, s'il y en a. Elles ne
    servent a rien et peuvent induire en erreur : on les
    signale sans les utiliser.
    """

    folder = sidecar_folder(root)

    if not os.path.isdir(folder):

        return []

    found = []

    for name in sorted(os.listdir(folder)):

        stem = name[:-4] if name.lower().endswith(".exe") else name

        if name.startswith("nova-server") and stem.endswith(")") and " (" in stem:

            found.append(name)

    return found


def rust_installed():

    """cargo est-il disponible ?"""

    return shutil.which("cargo") is not None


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

        print("Lance depuis la RACINE du projet :")

        print("  npm install")

        return 1

    print(f"Racine du projet : {root}")

    #
    # --------------------------------------------------
    # Mode web : le lanceur fait tourner le backend.

    if web_only:

        if wait_for_backend(timeout=2):

            print(
                "Un backend repond deja sur le port "
                f"{BACKEND_PORT} : il sera reutilise."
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

        finally:

            backend.terminate()

            try:

                backend.wait(timeout=10)

            except subprocess.TimeoutExpired:

                backend.kill()

    #
    # --------------------------------------------------
    # Mode bureau : Tauri demarre SON backend.

    sidecar = sidecar_path(root)

    if sidecar is None:

        print(
            "Le backend embarque est absent : "
            "frontend/src-tauri/binaries/nova-server-*.exe"
        )

        print("")

        print(
            "L'application de bureau en a besoin : c'est lui "
            "qui alimente l'interface. Construis-le d'abord :"
        )

        print(
            "  powershell -ExecutionPolicy Bypass "
            "-File scripts/build-sidecar.ps1"
        )

        print("")

        print(
            "En attendant, l'interface web fonctionne : "
            "npm run dev:web"
        )

        return 1

    print(
        "Backend embarque trouve : "
        f"{os.path.basename(sidecar)}"
    )

    strays = stray_copies(root)

    if strays:

        print("")

        print(
            "Copies renommees par Windows, inutilisees : "
            + ", ".join(strays)
        )

        print(
            "Elles ne genent pas le demarrage, mais elles "
            "alourdissent le dossier. Renomme le dossier "
            "binaries puis relance build-sidecar.ps1 pour "
            "repartir propre."
        )

        print("")

    if not rust_installed():

        print("")

        print(
            "cargo est introuvable : l'application de bureau "
            "demande la chaine Rust."
        )

        print(
            "Installe-la depuis https://rustup.rs, puis "
            "relance cette commande."
        )

        print("")

        print(
            "En attendant, l'interface web fonctionne : "
            "npm run dev:web"
        )

        return 1

    #
    # Un backend tourne peut-etre encore d'une session precedente :
    # il occuperait le port, et celui de Tauri echouerait. On
    # previent plutot que de laisser deviner.

    if wait_for_backend(timeout=2):

        print("")

        print(
            "Attention : un backend repond deja sur le port "
            f"{BACKEND_PORT}."
        )

        print(
            "Celui de l'application ne pourra pas s'y installer. "
            "Ferme l'ancienne session avant de continuer."
        )

        print("")

        return 1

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


if __name__ == "__main__":

    raise SystemExit(main())
