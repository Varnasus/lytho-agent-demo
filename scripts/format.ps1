# Format code for lytho-agent-demo

Write-Host "Formatting code..." -ForegroundColor Cyan

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

Write-Host "Running ruff format..." -ForegroundColor Yellow
ruff format .

Write-Host "Formatting complete!" -ForegroundColor Green