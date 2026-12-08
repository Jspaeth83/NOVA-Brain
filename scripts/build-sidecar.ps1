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
#
# LE CONTROLE DE CONTENU EST NOUVEAU, ET C'EST LA CORRECTION DE FOND :
#
# un build reussi ne prouvait rien. Une version precedente a produit
# un binaire de 13 Mo ou pandas n'etait pas, sans le moindre
# avertissement : le probleme n'apparaissait qu'a l'ouverture de
# l'interface, sous la forme
#
#     ModuleNotFoundError: No module named 'pandas'
#
# Le script refuse desormais de livrer un dossier de dependances trop
# maigre, et nomme les paquets manquants. Un echec ici coute une
# minute ; un echec a l'execution coute une session de debogage.

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$binaries = Join-Path $root "frontend/src-tauri/binaries"
$dist = Join-Path $root "dist/nova-server"

#
# Seuil de sante du dossier de dependances. Un backend NOVA complet
# (pandas, numpy, openpyxl, les lecteurs PDF, FastAPI, uvicorn) pese
# plusieurs centaines de Mo. En dessous de 80 Mo, c'est qu'un moteur
# vital n'est pas entre.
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

python -c "import pandas, numpy, openpyxl; print('pandas', pandas.__version__); print('numpy', numpy.__version__); print('openpyxl', openpyxl.__version__)"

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
    Write-Host "Le spec nomme desormais les modules qu'il n'a pas pu embarquer."
    exit 1
}

if (-not (Test-Path $dist)) {
    Write-Host "Echec : $dist introuvable."
    Write-Host "Verifiez la sortie de PyInstaller ci-dessus."
    exit 1
}

#
# 4. CONTROLE DE CONTENU.
#
# Un gel "reussi" peut avoir oublie un moteur : on mesure donc ce
# qui est reellement la, avant de livrer quoi que ce soit.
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

#
# Chaque moteur vital doit avoir une trace physique dans le gel.
#
$vital = @(
    "pandas",
    "numpy",
    "openpyxl",
    "fastapi",
    "uvicorn"
)

$missing = @()

foreach ($module in $vital) {
    $found = Get-ChildItem $internal -Recurse -Directory -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -eq $module }

    if (-not $found) {
        $missing += $module
    }
}

if ($missing.Count -gt 0) {
    Write-Host ""
    Write-Host "ATTENTION : paquets absents du gel : $($missing -join ', ')"
    Write-Host "Le binaire demarrera puis mourra a l'execution."
    Write-Host ""
    Write-Host "Piste la plus frequente : une version majeure de pandas"
    Write-Host "que les crochets de PyInstaller ne suivent pas encore."
    Write-Host "Le spec refuse desormais ce cas avant le gel."
    Write-Host ""
    Write-Host "Installation attendue :"
    Write-Host "  python -m pip install -r backend/requirements.txt"
    exit 1
}

if ($sizeMb -lt $minMegabytes) {
    Write-Host ""
    Write-Host "ATTENTION : $sizeMb Mo, alors que $minMegabytes Mo sont attendus."
    Write-Host "Tous les paquets vitaux sont presents, donc le gel est"
    Write-Host "probablement exploitable, mais verifie le demarrage :"
    Write-Host "  .\frontend\src-tauri\binaries\nova-server-<triplet>.exe"
    Write-Host ""
}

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

# 6. Copie vers src-tauri/binaries.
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

    Copy-Item (Join-Path $internal "*") $target -Recurse -Force

    Write-Host "Dependances copiees : $name"
}

Write-Host ""
Write-Host "Backend pret : $targetExe"
Write-Host "Taille des dependances livrees : $sizeMb Mo"
Write-Host ""
Write-Host "Etape suivante : npm run dev"
