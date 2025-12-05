.PHONY: install test lint format clean run help

help:
	@echo "Available commands:"
	@echo "  make install    - Install package and dependencies"
	@echo "  make test       - Run test suite"
	@echo "  make lint       - Run linters (ruff, mypy)"
	@echo "  make format     - Format code with ruff"
	@echo "  make clean      - Remove cache and build files"
	@echo "  make run        - Launch the CLI interface"

install:
	pip install -e ".[dev]"

test:
	pytest -v

lint:
	ruff check .
	mypy src/

format:
	ruff format .

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name ".coverage" -delete
	rm -rf htmlcov/
	rm -rf build/
	rm -rf dist/

run:
	python -m src.cli.interface