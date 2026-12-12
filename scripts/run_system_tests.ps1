# End-to-end system test: backend unit tests -> model evaluation -> live API smoke.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$py = Join-Path $root "MyAiVenv\Scripts\python.exe"
$backend = Join-Path $root "backend"
$model = Join-Path $root "ml\models\plant_model.keras"

if (-not (Test-Path $py)) { throw "venv python not found at $py. Create MyAiVenv first." }

Write-Host "`n=== 1) Backend unit tests (pytest) ===" -ForegroundColor Cyan
Push-Location $backend
& $py -m pytest -q
$pytestExit = $LASTEXITCODE
Pop-Location

Write-Host "`n=== 2) Model evaluation on held-out validation set ===" -ForegroundColor Cyan
if (Test-Path $model) {
    & $py (Join-Path $root "ml\src\evaluate.py")
} else {
    Write-Host "No trained model at $model; skipping evaluation." -ForegroundColor Yellow
}

Write-Host "`n=== 3) Live API smoke test ===" -ForegroundColor Cyan
$proc = Start-Process -FilePath $py `
    -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000" `
    -WorkingDirectory $backend -PassThru -WindowStyle Hidden

try {
    $img = Get-ChildItem -Path (Join-Path $root "data\validation\color") -Recurse -File `
        -Include *.JPG, *.jpg, *.png -ErrorAction SilentlyContinue | Select-Object -First 1
    $imgArg = if ($img) { $img.FullName } else { "" }
    & $py (Join-Path $root "scripts\api_smoke.py") "http://127.0.0.1:8000" $imgArg
} finally {
    if ($proc -and -not $proc.HasExited) { Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue }
}

if ($pytestExit -ne 0) { exit $pytestExit }
Write-Host "`nSystem tests completed successfully." -ForegroundColor Green
