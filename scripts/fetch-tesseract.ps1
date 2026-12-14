# Holt Tesseract (Windows, UB Mannheim) samt deutschen Sprachdaten nach backend/packaging/tesseract.
# Laeuft in der CI und lokal (PowerShell). Voraussetzung: Chocolatey ODER ein vorhandenes Tesseract.
$ErrorActionPreference = "Stop"
$dest = Join-Path $PSScriptRoot "..\backend\packaging\tesseract"
$src = "C:\Program Files\Tesseract-OCR"
if (-not (Test-Path "$src\tesseract.exe")) {
    choco install tesseract --no-progress -y
}
if (-not (Test-Path "$src\tesseract.exe")) { throw "Tesseract wurde nicht gefunden." }
if (Test-Path $dest) { Remove-Item $dest -Recurse -Force }
New-Item -ItemType Directory -Path "$dest\tessdata" | Out-Null
Copy-Item "$src\tesseract.exe" $dest
Copy-Item "$src\*.dll" $dest
foreach ($lang in "deu", "eng", "osd") {
    $target = "$dest\tessdata\$lang.traineddata"
    if (Test-Path "$src\tessdata\$lang.traineddata") {
        Copy-Item "$src\tessdata\$lang.traineddata" $target
    } else {
        Invoke-WebRequest "https://github.com/tesseract-ocr/tessdata_fast/raw/main/$lang.traineddata" -OutFile $target
    }
}
Copy-Item "$src\tessdata\configs" "$dest\tessdata\configs" -Recurse -ErrorAction SilentlyContinue
Copy-Item "$src\tessdata\tessconfigs" "$dest\tessdata\tessconfigs" -Recurse -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Path "$dest\licenses" -Force | Out-Null
if (Test-Path "$src\doc") {
    Copy-Item "$src\doc\*" "$dest\licenses" -Recurse -Force -ErrorAction SilentlyContinue
}
$notices = Join-Path $PSScriptRoot "..\frontend\public\THIRD-PARTY-NOTICES.txt"
if (Test-Path $notices) {
    Copy-Item $notices "$dest\licenses\THIRD-PARTY-NOTICES.txt" -Force
}
@"
Tesseract OCR (Windows build by UB Mannheim / MSYS2 MinGW-w64)
- Tesseract OCR (Apache-2.0): https://github.com/tesseract-ocr/tesseract
- Tesseract Sprachdaten tessdata_fast (Apache-2.0): https://github.com/tesseract-ocr/tessdata_fast
- UB Mannheim Windows Installer & Build-Skripte: https://github.com/UB-Mannheim/tesseract
- Leptonica (BSD-2-Clause): https://github.com/DanBloomberg/leptonica
- MSYS2 MINGW-packages (Quellcode aller mitgelieferten MinGW-w64-Laufzeit- und Bildbibliotheken,
  einschliesslich LGPL-2.1-Bibliotheken wie glib2/pango/fribidi/iconv/gettext, GCC-Runtime mit
  GCC Runtime Library Exception v3.1 sowie jbigkit/libjbig-0.dll unter GPL-2.0-or-later):
  https://github.com/msys2/MINGW-packages
  https://repo.msys2.org/mingw/sources/

Vollstaendige Lizenztexte und Urheberrechtsvermerke liegen in THIRD-PARTY-NOTICES.txt bei.
Auf Anfrage an dev@service-runner.org stellen wir den korrespondierenden Quellcode der
LGPL-/GPL-lizenzierten Binaerkomponenten auch direkt zur Verfuegung.
"@ | Set-Content -Encoding UTF8 "$dest\licenses\SOURCE-OFFER.txt"
Write-Host "Tesseract bereit: $dest"
