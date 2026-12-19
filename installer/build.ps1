# Builds dist\FIOGXBridge (PyInstaller) and dist\FIOGXBridge_Setup_*.exe (Inno Setup).
# Run from repo root:  powershell -ExecutionPolicy Bypass -File installer\build.ps1
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
$py = ".venv\Scripts\python.exe"

& $py installer\make_icon.py
& $py -m PyInstaller --noconfirm --clean --windowed --name FIOGXBridge `
    --icon "$PWD\installer\app.ico" --add-data "$PWD\installer\app.ico;." `
    --distpath dist --workpath build --specpath build `
    --exclude-module pymodbus --exclude-module PySide6.QtWebEngineCore `
    --exclude-module PySide6.QtWebEngineWidgets --exclude-module PySide6.QtPdf `
    main.py
if ($LASTEXITCODE) { throw "PyInstaller failed" }

$iscc = @("$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe", "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe") |
    Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $iscc) { throw "Inno Setup 6 not found (winget install JRSoftware.InnoSetup)" }
& $iscc /Q installer\setup.iss
if ($LASTEXITCODE) { throw "ISCC failed" }
Get-ChildItem dist\*.exe | Format-Table Name, @{n="MB"; e={[math]::Round($_.Length / 1MB, 1)}}
