$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $Python)) {
    throw "Virtual mühit tapılmadı. Əvvəlcə README-dəki quraşdırma addımlarını başladın."
}

Push-Location $ProjectRoot
try {
    & $Python -m compileall -q app greenbuild_xankendi tests
    & $Python -m pytest -q
    & $Python -m app.cli --version
    & $Python -m app.cli --help | Out-Null
    Write-Host "Bütün kod yoxlamaları uğurla tamamlandı." -ForegroundColor Green
}
finally {
    Pop-Location
}
