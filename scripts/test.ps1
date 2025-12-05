# Run tests for lytho-agent-demo

Write-Host "Running tests..." -ForegroundColor Cyan

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Run pytest
pytest -v

Write-Host "Tests complete!" -ForegroundColor Green