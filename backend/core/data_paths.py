"""
Emplacement unique des donnees NOVA.

REGLE ABSOLUE : cet emplacement ne depend JAMAIS du repertoire
depuis lequel on lance NOVA. Il depend uniquement de la session
utilisateur.

    Windows : %APPDATA%\NOVA
    macOS   : ~/Library/Application Support/NOVA
    Linux   : ~/.local/share/nova

L'ancien code faisait Path("vault"), un chemin relatif. Le dossier
des donnees changeait donc selon l'endroit d'ou on lancait le
programme : le projet, frontend/, ou le dossier de Tauri. NOVA
pouvait lire un vault different d'un lancement a l'autre, ou en
creer un nouveau au mauvais endroit.

Un utilisateur peut forcer un autre emplacement avec la variable
d'environnement NOVA_DATA_DIR, utile pour un test isole.
"""

import os
import shutil
import sys
from pathlib import Path
from typing import Optional

APP_NAME = "NOVA"

ENV_OVERRIDE = "NOVA_DATA_DIR"

#
# Ancien emplacement relatif. Sert uniquement a detecter un vault
# laisse dans un dossier de projet et a le signaler, jamais a lire.
#

LEGACY_RELATIVE = "vault"


class DataPaths:

    """
    Resout et prepare les dossiers de donnees de l'utilisateur.
    """

    def __init__(
        self,
        override: Optional[str] = None,
    ):

        forced = override or os.environ.get(
            ENV_OVERRIDE
        )

        if forced:

            self.root = Path(forced).expanduser()

        else:

            self.root = (
                self._default_root()
            )

    def _default_root(self) -> Path:

        if sys.platform.startswith("win"):

            base = os.environ.get(
                "APPDATA"
            )

            if base:

                return Path(base) / APP_NAME

            return Path.home() / APP_NAME

        if sys.platform == "darwin":

            return (
                Path.home()
                / "Library"
                / "Application Support"
                / APP_NAME
            )

        base = os.environ.get("XDG_DATA_HOME")

        if base:

            return Path(base) / "nova"

        return (
            Path.home() / ".local" / "share" / "nova"
        )

    #
    # Dossiers

    @property
    def vault(self) -> Path:

        return self.root

    @property
    def imports(self) -> Path:

        return self.root / "Imports"

    @property
    def accounts(self) -> Path:

        return self.root / "comptes.json"

    @property
    def mail(self) -> Path:

        return self.root / "mail.json"

    @property
    def watch(self) -> Path:

        return self.root / "veille.json"

    @property
    def portfolio(self) -> Path:

        return self.root / "portefeuille.json"

    def config_file(
        self,
        name: str,
    ) -> Path:

        """Chemin d'un fichier de configuration du vault."""

        return self.root / name

    def ensure(self) -> Path:

        """
        Cree l'arborescence si elle n'existe pas et retourne la
        racine. Appelee au demarrage : NOVA doit demarrer sur un
        dossier vide, sans erreur.
        """

        self.root.mkdir(
            parents=True,
            exist_ok=True,
        )

        for folder in (
            "Suppliers",
            "Customers",
            "Pricing",
            "Contracts",
            "Catalogues",
            "IntelligenceCache",
            "Territory",
            "FollowSources",
            "Imports",
        ):

            (
                self.root / folder
            ).mkdir(
                parents=True,
                exist_ok=True,
            )

        self._copy_examples()

        return self.root

    def _copy_examples(self) -> None:

        """
        Pose les fichiers d'exemple a cote de la configuration
        reelle, pour que l'utilisateur voie le format attendu. Ne
        remplace jamais un fichier existant.
        """

        pairs = (
            (
                "comptes.example.json",
                "comptes.json",
            ),
            (
                "mail.example.json",
                "mail.json",
            ),
            (
                "veille.example.json",
                "veille.json",
            ),
            (
                "portefeuille.example.json",
                "portefeuille.json",
            ),
        )

        origin = self._examples_dir()

        if origin is None:

            return

        for source_name, target_name in pairs:

            source = origin / source_name

            target = self.root / target_name

            if not source.is_file():

                continue

            if target.exists():

                continue

            try:

                shutil.copyfile(source, target)

            except OSError:

                continue

    def _examples_dir(self) -> Optional[Path]:

        """
        Dossier des gabarits livres avec le programme. Le projet
        porte vault/*.example.json ; on le retrouve depuis la
        position de ce fichier.
        """

        here = Path(__file__).resolve()

        for parent in here.parents:

            candidate = parent / "vault"

            if (
                candidate
                / "mail.example.json"
            ).is_file():

                return candidate

        return None

    def find_legacy_vaults(self) -> list:

        """
        Cherche un ancien dossier "vault" dans le repertoire
        courant et remonte les parents. Sert a AVERTIR, jamais a
        lire : c'est ce dossier qui causait le melange des donnees
        selon l'endroit de lancement.
        """

        found = []

        current = Path.cwd().resolve()

        for candidate_dir in (
            current,
            *current.parents,
        ):

            candidate = (
                candidate_dir / LEGACY_RELATIVE
            )

            if not candidate.is_dir():

                continue

            if candidate.resolve() == (
                self.root.resolve()
            ):

                continue

            found.append(candidate)

        return found

    def describe(self) -> dict:

        return {
            "root": str(self.root),
            "vault": str(self.vault),
            "exists": self.root.exists(),
            "override": ENV_OVERRIDE in os.environ,
        }


_default: Optional[DataPaths] = None


def data_paths() -> DataPaths:

    """Instance partagee, pour eviter de recalculer partout."""

    global _default

    if _default is None:

        _default = DataPaths()

    return _default


def reset_data_paths() -> None:

    """Oublie l'instance partagee. Utile aux tests."""

    global _default

    _default = None
