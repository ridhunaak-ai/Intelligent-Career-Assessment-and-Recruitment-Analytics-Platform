$ProjectRoot = Split-Path -Parent $PSScriptRoot
$PythonExe = Join-Path $ProjectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $PythonExe)) {
    throw "Virtual environment not found. Run: cd $ProjectRoot; python -m venv .venv; .\.venv\Scripts\Activate.ps1; python -m pip install -r requirements.txt"
}

Set-Location $ProjectRoot
$env:PYTHONPATH = $ProjectRoot
& $PythonExe -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
