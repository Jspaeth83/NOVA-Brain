"""
Obsolete : l'emplacement des donnees est gere par
backend.core.storage.workspace.Workspace (et AppPaths).
Ce module est conserve vide pour ne casser aucun import residuel.
"""

from backend.core.storage.workspace import Workspace


def data_paths():

    return Workspace.current()
