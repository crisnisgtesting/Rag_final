# Development setup for Windows (PowerShell 5.1+).
# Creates venv, installs dependencies, optionally starts local pgserver,
# applies migrations to DATABASE_URL in config/.env, and validates environment.

param(
    [switch],
    [int] = 5432,
    [string] = "fmm_dev"
)

Continue = "Stop"
 = Split-Path -Parent 
Set-Location -LiteralPath 

if (-not (Test-Path -LiteralPath ".venv")) {
    Write-Host "Creating virtual environment (.venv) with Python 3.11..."
    py -3.11 -m venv .venv
}
 = Join-Path  ".venv\Scripts\python.exe"

Write-Host "Installing dependencies..."
&  -m pip install --upgrade pip
&  -m pip install -r requirements-dev.txt

if () {
    Write-Host "Starting local pgserver (dev only)..."
    &  scripts\dev_db.py start --port  --database 
    Write-Host "If using this local DB, set DATABASE_URL in config/.env accordingly."
}

Write-Host "Running setup (migrations against DATABASE_URL)..."
&  scripts\setup.py
if ( -ne 0) { exit  }

Write-Host "Validating environment..."
&  scripts\validate_environment.py
if ( -ne 0) { exit  }

Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. Configure config\.env (DATABASE_URL, provider keys as needed)"
Write-Host "  2. Create an administrator:"
Write-Host "       .venv\Scripts\python.exe scripts\create_admin.py --username admin --email you@example.com"
Write-Host "  3. Start the API:  .venv\Scripts\python.exe -m app"
Write-Host "  4. Start the UI:   .venv\Scripts\python.exe -m streamlit run frontend\streamlit_app.py"
