# NOVA - fabrication du backend executable.
#
# A LANCER UNE SEULE FOIS, sur le poste qui doit recevoir
# l'application. PyInstaller ne compile pas en croise : le binaire
# Windows se fabrique sur Windows.
#
# Resultat : src-tauri/binaries/nova-server-x86_64-pc-windows-msvc.exe
# et son dossier de dependances, prets pour la compilation Tauri.
#
# CHEMIN DE SORTIE : PyInstaller ecrit dans <racine>/dist, pas dans
# le dossier du fichier .spec. Une version precedente cherchait dans
# backend/dist et concluait a un echec alors que le backend etait
# bien fabrique.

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

# 4. Copie vers src-tauri/binaries.
New-Item -ItemType Directory -Force -Path $binaries | Out-Null

$targetExe = Join-Path $binaries "nova-server-$triple.exe"

Copy-Item (Join-Path $dist "nova-server.exe") $targetExe -Force

#
# Le dossier _internal doit accompagner l'executable : c'est lui
# qui porte les dependances en mode onedir.
#
$targetInternal = Join-Path $binaries "nova-server-$triple._internal"

if (Test-Path $targetInternal) {
    Remove-Item $targetInternal -Recurse -Force
}

$sourceInternal = Join-Path $dist "_internal"

if (Test-Path $sourceInternal) {
    Copy-Item $sourceInternal $targetInternal -Recurse -Force
}

#
# Le dossier dist est desormais inutile : Tauri utilise la copie
# faite dans binaries.
#
Write-Host ""
Write-Host "Backend pret : $targetExe"

if (Test-Path $targetInternal) {
    Write-Host "Dependances : $targetInternal"
} else {
    Write-Host "ATTENTION : dossier _internal absent."
    Write-Host "L'executable ne demarrera pas sans lui."
}

Write-Host ""
Write-Host "Etape suivante : npm run tauri build"
