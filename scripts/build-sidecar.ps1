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
# ==================================================
# TROIS EMPLACEMENTS, ET C'EST LA CORRECTION DE FOND
# ==================================================
#
# Le binaire est lance depuis TROIS endroits differents selon le
# mode, et PyInstaller cherche son dossier de dependances a cote de
# LUI-MEME, pas a l'endroit ou on l'a construit :
#
#   1. frontend/src-tauri/binaries/         le depot, et l'endroit
#                                           d'ou Tauri part
#   2. frontend/src-tauri/target/debug/     la ou Tauri COPIE le
#                                           binaire pour npm run dev
#   3. le dossier de l'application installee, pour la version livree
#
# Une version precedente ne couvrait que le premier. Resultat en
# mode developpement :
#
#     [PYI-27452:ERROR] Failed to load Python DLL
#       '...\src-tauri\target\debug\_internal\python313.dll'.
#     LoadLibrary: Le module specifie est introuvable.
#
# Tauri copiait bien l'executable dans target/debug, mais laissait
# le dossier _internal derriere lui : le binaire se retrouvait nu,
# sans Python, et mourait avant d'ouvrir le port 8000. L'interface
# n'avait plus personne a qui parler, d'ou les ECONNREFUSED sur
# /workspace, /briefing et /knowledge.
#
# LE CONTROLE DE CONTENU MESURE LA TAILLE, PAS LA FORME DU RANGEMENT.
#
# Une version precedente cherchait un DOSSIER portant le nom de
# chaque paquet. C'etait une erreur de methode : PyInstaller range
# souvent un paquet dans l'archive PYZ, ou sous un autre nom, sans
# creer de dossier a son nom. Le controle declarait donc absents
# des paquets bel et bien embarques.
#
# Seule la TAILLE est un signal fiable : elle grandit de ce que les
# moteurs pesent. Un backend NOVA complet depasse les 80 Mo ;
# l'ancien binaire ampute en pesait 13.

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$binaries = Join-Path $root "frontend/src-tauri/binaries"
$targetDebug = Join-Path $root "frontend/src-tauri/target/debug"
$dist = Join-Path $root "dist/nova-server"

#
# Seuil de sante du dossier de dependances.
#
$minMegabytes = 80

Write-Host "NOVA - fabrication du backend executable"
Write-Host "Racine : $root"
Write-Host ""

# 1. PyInstaller est-il present ?
python -c "import PyInstaller" 2>$null

if ($LASTEXITCODE -ne 0) {
    Write-Host "PyInstaller absent. Installation..."
    python -m pip install --upgrade pyinstaller
}

#
# 2. Les dependances sont-elles dans CET interpreteur ?
#
# C'est lui qui decide de ce qui entre dans le binaire : installer
# pandas ailleurs ne sert a rien.
#
Write-Host "Verification des dependances..."

python -c "import pandas, numpy, openpyxl, fastapi, uvicorn; print('pandas', pandas.__version__); print('numpy', numpy.__version__); print('openpyxl', openpyxl.__version__); print('fastapi', fastapi.__version__); print('uvicorn', uvicorn.__version__)"

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "Echec : un moteur de lecture manque dans cet interpreteur."
    Write-Host "Installe-les, puis relance :"
    Write-Host "  python -m pip install -r backend/requirements.txt"
    exit 1
}

# 3. Gel du backend.
Write-Host ""
Write-Host "Gel du backend. Cela prend plusieurs minutes."

Push-Location $root

python -m PyInstaller --noconfirm --clean backend/nova_server.spec

$gelResult = $LASTEXITCODE

Pop-Location

if ($gelResult -ne 0) {
    Write-Host ""
    Write-Host "Echec du gel. La raison est dans la sortie ci-dessus."
    exit 1
}

if (-not (Test-Path $dist)) {
    Write-Host "Echec : $dist introuvable."
    exit 1
}

#
# 4. CONTROLE DE CONTENU.
#
Write-Host ""
Write-Host "Controle du contenu gele..."

$internal = Join-Path $dist "_internal"

if (-not (Test-Path $internal)) {
    Write-Host "Echec : $internal absent du build."
    exit 1
}

$sizeBytes = (
    Get-ChildItem $internal -Recurse -File |
    Measure-Object -Property Length -Sum
).Sum

$sizeMb = [math]::Round($sizeBytes / 1MB, 1)

Write-Host "Dossier de dependances : $sizeMb Mo"

if ($sizeMb -lt $minMegabytes) {
    Write-Host ""
    Write-Host "ATTENTION : $sizeMb Mo, alors que $minMegabytes Mo sont attendus."
    Write-Host "C'est le signe d'un moteur vital qui n'est pas entre."
    Write-Host ""
    Write-Host "Deux causes possibles :"
    Write-Host "  - pandas en version 3.x, que les crochets de PyInstaller"
    Write-Host "    6.22.3 ne suivent pas encore. Corrige par :"
    Write-Host "      python -m pip install -r backend/requirements.txt"
    Write-Host "  - un cache de build incomplet. Corrige par :"
    Write-Host "      Remove-Item -Recurse -Force build, dist"
    Write-Host ""
    exit 1
}

Write-Host "Taille conforme : un backend complet est entre."

# 5. Nom attendu par Tauri : suffixe du triplet de la machine.
$triple = (rustc --print host-tuple).Trim()

if (-not $triple) {
    $triple = "x86_64-pc-windows-msvc"
}

Write-Host "Triplet detecte : $triple"

$sourceExe = Join-Path $dist "nova-server.exe"

if (-not (Test-Path $sourceExe)) {
    Write-Host "Echec : $sourceExe introuvable."
    exit 1
}

#
# 6. Copie du dossier de dependances vers CHAQUE emplacement.
#
# La fonction qui suit sert les trois endroits ou le binaire peut
# etre lance. Le dossier cible est recree a chaque fois : une copie
# partielle d'une execution precedente laisserait un melange de
# fichiers anciens et recents, plus difficile a diagnostiquer
# qu'une absence franche.
#
function Copy-InternalTo {
    param(
        [string]$Destination,
        [string]$Label
    )

    if (-not (Test-Path $Destination)) {
        New-Item -ItemType Directory -Force -Path $Destination | Out-Null
    }

    $target = Join-Path $Destination "_internal"

    if (Test-Path $target) {
        Remove-Item $target -Recurse -Force
    }

    New-Item -ItemType Directory -Force -Path $target | Out-Null

    Copy-Item (Join-Path $internal "*") $target -Recurse -Force

    Write-Host "Dependances copiees : $Label"
}

#
# 6a. Le depot : c'est d'ici que Tauri part, et il y cherche
#     "binaries/nova-server-<triplet>".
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

foreach ($name in @(
    "nova-server-$triple._internal",
    "_internal"
)) {
    $target = Join-Path $binaries $name

    New-Item -ItemType Directory -Force -Path $target | Out-Null

    Copy-Item (Join-Path $internal "*") $target -Recurse -Force

    Write-Host "Dependances copiees : $name"
}

#
# 6b. target/debug : la ou Tauri COPIE le binaire pour npm run dev.
#
# C'est l'emplacement qui manquait, et c'est lui qui produisait :
#
#     [PYI-27452:ERROR] Failed to load Python DLL
#       '...\target\debug\_internal\python313.dll'
#
# Ce dossier n'existe qu'apres une premiere compilation Rust. On ne
# le cree donc que s'il est deja la : inutile de fabriquer une
# arborescence que Cargo effacera au premier build.
#
if (Test-Path $targetDebug) {

    Copy-InternalTo `
        -Destination $targetDebug `
        -Label "target/debug/_internal"

    #
    # Le binaire copie par Tauri s'appelle "nova-server-<triplet>".
    # Si PyInstaller a produit un _internal sans suffixe, c'est ce
    # nom que lui cherchera.
    #

} else {

    Write-Host ""
    Write-Host "target/debug absent : compile une premiere fois avec"
    Write-Host "  npm run dev"
    Write-Host "puis relance ce script pour y deposer les dependances."

}

Write-Host ""
Write-Host "Backend pret : $targetExe"
Write-Host "Taille des dependances livrees : $sizeMb Mo"
Write-Host ""
Write-Host "Verification rapide, avant Tauri :"
Write-Host "  .\frontend\src-tauri\binaries\nova-server-$triple.exe"
