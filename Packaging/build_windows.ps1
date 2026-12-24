# build_windows.ps1 — build portable Windows di N47Lens 0.3.0 (PyInstaller onedir + zip).
# Uso: pwsh -File Packaging\build_windows.ps1   dalla root del progetto.
$ErrorActionPreference = "Stop"
$Versione = "0.3.0"
$Progetto = Split-Path -Parent $PSScriptRoot
Set-Location $Progetto

# 1. Build PyInstaller onedir (spec condiviso)
python -m PyInstaller --clean --noconfirm "Packaging\N47Lens.spec"
if ($LASTEXITCODE -ne 0) { throw "PyInstaller fallito (exit $LASTEXITCODE)" }

# 2. Cartella di stage col nome del bundle
$Bundle = Join-Path $Progetto "dist\N47Lens"
$NomeBundle = "N47Lens-$Versione-Windows-x86_64"
$Stage = Join-Path $Progetto "dist\$NomeBundle"
if (-not (Test-Path $Bundle)) { throw "Bundle non trovato: $Bundle" }
if (Test-Path $Stage) { Remove-Item -Recurse -Force $Stage }
Move-Item $Bundle $Stage

# 3. File leggibili in radice del bundle (oltre a _internal)
Copy-Item "n47lens.example.toml" $Stage
Copy-Item "LICENSE" $Stage
Copy-Item "Packaging\LEGGIMI.txt" $Stage

# 4. Zip + SHA256 in Release\
$Release = Join-Path $Progetto "Release"
New-Item -ItemType Directory -Force -Path $Release | Out-Null
$Zip = Join-Path $Release "$NomeBundle.zip"
if (Test-Path $Zip) { Remove-Item -Force $Zip }
Compress-Archive -Path $Stage -DestinationPath $Zip -CompressionLevel Optimal
$Hash = (Get-FileHash -Algorithm SHA256 $Zip).Hash.ToLower()
"$Hash  $NomeBundle.zip" | Set-Content -Encoding ascii "$Zip.sha256"

# 5. Riepilogo
$Lunghezza = (Get-Item $Zip).Length
Write-Output "Bundle:   $Stage"
Write-Output "Artefatto: $Zip"
Write-Output "Dimensione: $Lunghezza byte"
Write-Output "SHA256:   $Hash"
