$ErrorActionPreference = "Stop"

$Python = ".\.venv-pygame\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    $Python = ".\.venv\Scripts\python.exe"
}
if (-not (Test-Path $Python)) {
    $Python = "python"
}

$env:PYTHONPATH = "src"
& $Python -m duckhunt.main
