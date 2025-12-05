# Install dependencies for lytho-agent-demo

Write-Host "Installing lytho-agent-demo dependencies..." -ForegroundColor Cyan

# Check if virtual environment exists
if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv .venv
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
.\.venv\Scripts\Activate.ps1

# Install package with dev dependencies
Write-Host "Installing package and dependencies..." -ForegroundColor Yellow
pip install -e ".[dev]"

Write-Host "Installation complete!" -ForegroundColor Green
Write-Host "Run '.\scripts\test.ps1' to verify installation" -ForegroundColor Cyan