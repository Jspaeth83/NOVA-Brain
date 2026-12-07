# NOVA - installation complete, a lancer UNE FOIS.
#
# Ce script prepare un poste pour que NOVA s'ouvre ensuite d'un
# simple double-clic sur son icone. Il fait, dans l'ordre :
#
#   1. verification de Python, Node et Rust
#   2. installation des dependances Python et JavaScript
#   3. fabrication du backend executable (PyInstaller)
#   4. compilation de l'application de bureau (Tauri)
#
# Resultat : un installateur dans
#   frontend/src-tauri/target/release/bundle/
# a lancer une seule fois. Ensuite, l'icone sur le bureau suffit.

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot

Write-Host ""
Write-Host "====================================="
Write-Host "  NOVA - installation"
Write-Host "====================================="
Write-Host ""

# 1. Outils necessaires.
Write-Host "[1/4] Verification des outils..."

foreach ($tool in @("python", "node", "npm", "rustc")) {

    $found = Get-Command $tool -ErrorAction SilentlyContinue

    if (-not $found) {
        Write-Host "  MANQUANT : $tool"
        Write-Host "  Installez-le puis relancez ce script."
        exit 1
    }

    Write-Host "  OK : $tool"
}

# 2. Dependances.
Write-Host ""
Write-Host "[2/4] Dependances Python..."

Push-Location $root
python -m pip install --upgrade -r requirements.txt
python -m pip install --upgrade pyinstaller
Pop-Location

Write-Host "Dependances JavaScript..."

Push-Location (Join-Path $root "frontend")
npm install
Pop-Location

# 3. Backend executable.
Write-Host ""
Write-Host "[3/4] Fabrication du backend..."

& (Join-Path $root "scripts/build-sidecar.ps1")

# 4. Application.
Write-Host ""
Write-Host "[4/4] Compilation de l'application."
Write-Host "      Cela prend plusieurs minutes."

Push-Location (Join-Path $root "frontend")
npm run tauri build
Pop-Location

Write-Host ""
Write-Host "====================================="
Write-Host "  Termine."
Write-Host "  Installateur dans :"
Write-Host "  frontend/src-tauri/target/release/bundle/"
Write-Host "====================================="
Write-Host ""
