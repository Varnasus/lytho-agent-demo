# Run linters for lytho-agent-demo

Write-Host "Running linters..." -ForegroundColor Cyan

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

Write-Host "Running ruff..." -ForegroundColor Yellow
ruff check .

Write-Host "Running mypy..." -ForegroundColor Yellow
mypy src/

Write-Host "Linting complete!" -ForegroundColor Green