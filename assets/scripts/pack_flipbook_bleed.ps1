param(
    [Parameter(Mandatory = $true)][string]$InputDir,
    [Parameter(Mandatory = $true)][string]$OutputFile,
    [ValidateSet(2, 4, 8)][int]$Grid = 4,
    [int]$Size = 1024
)

$ErrorActionPreference = "Stop"

$magick = Get-Command magick -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -First 1
if (-not $magick) {
    $found = Get-ChildItem "C:\Program Files\ImageMagick*\magick.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1
    if ($found) { $magick = $found.FullName }
}
if (-not $magick) {
    throw "ImageMagick (magick.exe) nao encontrado no PATH nem em C:\Program Files\ImageMagick*."
}

$cleanDir = Join-Path ([System.IO.Path]::GetDirectoryName((Resolve-Path $InputDir).Path)) ((Split-Path $InputDir -Leaf) + "_bleed")
New-Item -ItemType Directory -Force -Path $cleanDir | Out-Null

$pngs = Get-ChildItem -Path $InputDir -Filter "*.png" | Sort-Object Name
if (-not $pngs) {
    throw "Nenhum PNG encontrado em $InputDir"
}

foreach ($img in $pngs) {
    $dst = Join-Path $cleanDir $img.Name
    & $magick $img.FullName "(" "+clone" -alpha extract ")" "(" -clone 0 -alpha off -morphology Dilate Disk:3 ")" -delete 0 -swap 0,1 -compose CopyOpacity -composite $dst
    if ($LASTEXITCODE -ne 0) { throw "Falha no alpha-bleed em $($img.Name)" }
}

$py = if (Test-Path "..\CatalogRNG_Tools\.venv-sfx\Scripts\python.exe") {
    "..\CatalogRNG_Tools\.venv-sfx\Scripts\python.exe"
} elseif (Test-Path ".\.venv-sfx\Scripts\python.exe") {
    ".\.venv-sfx\Scripts\python.exe"
} else {
    "python"
}
& $py "assets/scripts/pack_flipbook.py" --input $cleanDir --output $OutputFile --grid $Grid --size $Size
if ($LASTEXITCODE -ne 0) { throw "Falha ao empacotar flipbook." }
Write-Host "[pack_flipbook_bleed] Pronto: $OutputFile"
