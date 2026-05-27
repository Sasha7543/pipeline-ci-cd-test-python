$ErrorActionPreference = "Stop"

$Python = ".\.venv-pygame\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    $Python = ".\.venv\Scripts\python.exe"
}
if (-not (Test-Path $Python)) {
    $Python = "python"
}

New-Item -ItemType Directory -Force -Path "reports" | Out-Null

& $Python -m pytest --html=reports/pytest-report.html --self-contained-html
& $Python -m flake8 src tests --format=html --htmldir=reports/flake8-report

Write-Host "Pipeline finished successfully."
Write-Host "Pytest report: reports/pytest-report.html"
Write-Host "Flake8 report: reports/flake8-report/index.html"
