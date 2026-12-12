# Sync model label artifacts from ml/ into the backend (single source of truth).
# Byte-safe copy only — never re-encode here, or Persian text breaks.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

$src = Join-Path $root "ml\models"
$dst = Join-Path $root "backend\app\data"

foreach ($file in @("class_names.json", "labels.json", "plants.json")) {
    $from = Join-Path $src $file
    if (Test-Path $from) {
        Copy-Item $from (Join-Path $dst $file) -Force
        Write-Host "synced $file -> backend\app\data" -ForegroundColor Green
    } else {
        Write-Host "skip (missing): $from" -ForegroundColor Yellow
    }
}

Write-Host "Artifacts synced. Restart the backend to load the new model." -ForegroundColor Cyan
