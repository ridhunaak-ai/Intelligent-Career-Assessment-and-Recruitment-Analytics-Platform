$ProjectRoot = Split-Path -Parent $PSScriptRoot
$PythonExe = Join-Path $ProjectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $PythonExe)) {
    throw "Virtual environment not found. Run: cd $ProjectRoot; python -m venv .venv; .\.venv\Scripts\Activate.ps1; python -m pip install -r requirements.txt"
}

Set-Location $ProjectRoot
$env:PYTHONPATH = $ProjectRoot
$env:BACKEND_URL = "http://localhost:8000"
& $PythonExe -m streamlit run frontend/streamlit_app.py --server.port 8501 --server.address localhost
