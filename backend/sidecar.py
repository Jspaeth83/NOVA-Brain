"""
Point d'entree du backend pour l'executable.

PyInstaller ne peut pas executer directement un processus uvicorn :
il lui faut une fonction Python qui lance le serveur. Ce fichier
est cette fonction.

GARDE-FOU DE FIN DE PROCESSUS, ET C'EST LE POINT CRITIQUE :

lorsqu'un executable PyInstaller est lance par l'application de
bureau, il nait d'un processus parent a qui l'on a demande de
mourir avec lui. Mais quand l'application lance un backend gele,
le processus tue est le LANCEUR, pas le serveur : celui-ci
survivrait, garderait le port 8000 occupe, et le prochain
demarrage echouerait en silence.

Le remede : un fil de surveillance qui verifie regulierement que
le processus parent est toujours vivant. Des qu'il disparait, le
serveur s'arrete de lui-meme.

Le parent est transmis par le lanceur dans la variable
d'environnement NOVA_PARENT_PID. Sans cette variable, la
surveillance ne s'active pas : le mode developpement n'est pas
touche.

IMPORT EXPLICITE DE L'APPLICATION, ET C'EST LE POINT SUBTIL :

uvicorn.run recoit une CHAINE — "backend.api.main:app" — et
charge le module a l'execution, par son nom. L'analyse de
PyInstaller ne voit donc jamais cette dependance : elle lit le
code, et une chaine de caracteres n'est pas un import. L'executable
se construisait sans le paquet backend, et mourait au demarrage :

    ModuleNotFoundError: No module named 'backend.api'

L'import ci-dessous, inutilise a l'oeil, force l'analyse a
embarquer le paquet entier. C'est sa seule fonction.
"""

import os
import sys
import threading
import time
from typing import Optional

#
# Import de l'application FastAPI. PyInstaller le suit et embarque
# le paquet backend. Ne pas retirer : rien ici ne s'en sert
# directement, uvicorn le recharge par son nom.
#
from backend.api.main import app as _app  # noqa: F401

HOST = "127.0.0.1"
PORT = 8000
CHECK_SECONDS = 3.0


def parent_pid() -> Optional[int]:

    raw = os.environ.get("NOVA_PARENT_PID", "")

    if not raw.strip().isdigit():

        return None

    return int(raw.strip())


def parent_alive(pid: int) -> bool:

    """
    Le processus parent repond-il encore ?

    Sous Windows, on interroge OpenProcess ; ailleurs, le signal
    0 suffit a savoir si le processus existe.
    """

    if sys.platform.startswith("win"):

        import ctypes

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000

        kernel = ctypes.windll.kernel32

        handle = kernel.OpenProcess(
            PROCESS_QUERY_LIMITED_INFORMATION,
            False,
            pid,
        )

        if not handle:

            return False

        kernel.CloseHandle(handle)

        return True

    try:

        os.kill(pid, 0)

    except OSError:

        return False

    return True


def watch_parent() -> None:

    pid = parent_pid()

    if pid is None:

        return

    def loop() -> None:

        while True:

            time.sleep(CHECK_SECONDS)

            if parent_alive(pid):

                continue

            print(
                "[NOVA] Application fermee : "
                "arret du serveur.",
                flush=True,
            )

            os._exit(0)

    thread = threading.Thread(
        target=loop,
        daemon=True,
    )

    thread.start()

    print(
        f"[NOVA] Surveillance du parent {pid} active.",
        flush=True,
    )


def serve() -> None:

    """Lance le serveur. C'est la fonction appelee par PyInstaller."""

    import uvicorn

    watch_parent()

    print(
        f"[NOVA] Serveur sur http://{HOST}:{PORT}",
        flush=True,
    )

    #
    # On passe l'objet deja importe plutot qu'une chaine : si le
    # module a ete embarque, autant s'en servir directement. Le
    # chargement par nom reste un filet, pour le cas d'un ajout
    # de module non importe ici.
    #
    uvicorn.run(
        _app,
        host=HOST,
        port=PORT,
        log_level="info",
    )


if __name__ == "__main__":

    serve()
