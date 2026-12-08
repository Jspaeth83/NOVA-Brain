# NOVA - fabrication du backend executable.
#
# A LANCER UNE SEULE FOIS, sur le poste qui doit recevoir
# l'application. PyInstaller ne compile pas en croise : le binaire
# Windows se fabrique sur Windows.
#
# CE QUE LE SCRIPT PRODUIT, dans frontend/src-tauri/binaries :
#
#   nova-server-<triplet>.exe        l'executable attendu par Tauri
#   nova-server-<triplet>._internal  sa copie, pour Tauri
#   _internal                        la meme, sous le nom simple
#
# POURQUOI DEUX COPIES DU DOSSIER : PyInstaller en mode onedir
# ecrit un executable qui cherche son dossier de dependances sous
# le nom "_internal", sans suffixe. Tauri recopie le binaire en le
# renommant d'apres le triplet, mais laisse le dossier tel quel.
# Au lancement, l'executable cherche donc "_internal" et ne le
# trouve pas :
#
#     Failed to load Python DLL '...\_internal\python313.dll'
#
# On livre les deux noms. Aucun des deux ne gene l'autre.

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$binaries = Join-Path $root "frontend/src-tauri/binaries"
$dist = Join-Path $root "dist/nova-server"

Write-Host "NOVA - fabrication du backend executable"
Write-Host "Racine : $root"
Write-Host ""

# 1. PyInstaller est-il present ?
python -c "import PyInstaller" 2>$null

if ($LASTEXITCODE -ne 0) {
    Write-Host "PyInstaller absent. Installation..."
    python -m pip install --upgrade pyinstaller
}

# 2. Gel du backend.
Write-Host "Gel du backend. Cela prend plusieurs minutes."

Push-Location $root

python -m PyInstaller --noconfirm --clean backend/nova_server.spec

Pop-Location

if (-not (Test-Path $dist)) {
    Write-Host "Echec : $dist introuvable."
    Write-Host "Verifiez la sortie de PyInstaller ci-dessus."
    exit 1
}

# 3. Nom attendu par Tauri : suffixe du triplet de la machine.
$triple = (rustc --print host-tuple).Trim()

if (-not $triple) {
    $triple = "x86_64-pc-windows-msvc"
}

Write-Host "Triplet detecte : $triple"

$sourceExe = Join-Path $dist "nova-server.exe"
$sourceInternal = Join-Path $dist "_internal"

if (-not (Test-Path $sourceExe)) {
    Write-Host "Echec : $sourceExe introuvable."
    exit 1
}

if (-not (Test-Path $sourceInternal)) {
    Write-Host "ATTENTION : dossier _internal absent du build."
    Write-Host "L'executable ne demarrera pas sans lui."
    exit 1
}

# 4. Copie vers src-tauri/binaries.
#
# Le dossier cible est recree a chaque fois : une copie partielle
# d'une execution precedente laisserait un melange de fichiers
# anciens et recents, plus difficile a diagnostiquer qu'une
# absence franche.
#
if (Test-Path $binaries) {
    Remove-Item $binaries -Recurse -Force
}

New-Item -ItemType Directory -Force -Path $binaries | Out-Null

$targetExe = Join-Path $binaries "nova-server-$triple.exe"

Copy-Item $sourceExe $targetExe -Force

#
# Le dossier de dependances, sous les DEUX noms :
#
#   - avec le triplet, pour que Tauri l'emporte avec le binaire ;
#   - sans suffixe, parce que c'est le nom que l'executable
#     lui-meme cherche au lancement.
#
# Copy-Item copie le CONTENU d'un dossier : on cree donc la cible
# avant, sinon PowerShell refuse avec DirectoryNotFoundException.
#
foreach ($name in @(
    "nova-server-$triple._internal",
    "_internal"
)) {
    $target = Join-Path $binaries $name

    New-Item -ItemType Directory -Force -Path $target | Out-Null

    Copy-Item (Join-Path $sourceInternal "*") $target -Recurse -Force

    Write-Host "Dependances copiees : $name"
}

Write-Host ""
Write-Host "Backend pret : $targetExe"
Write-Host ""
Write-Host "Etape suivante : npm run dev"
