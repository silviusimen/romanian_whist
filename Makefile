# Romanian Whist Makefile
# Provides convenient commands for development and gameplay

.PHONY: help play quick quick8 test demo clean lint format check install

# Default target
.DEFAULT_GOAL := help

# Python interpreter
PYTHON := python3

# Game script
GAME := romanian_whist.py

## Help - Show available commands
help:
	@echo "Romanian Whist - Available Commands"
	@echo "=================================="
	@echo ""
	@echo "Game Commands:"
	@echo "  make play              - Start game with interactive setup"
	@echo "  make quick             - Quick start with defaults (4 players, 1-8-1, 'Human')"
	@echo "  make quick8            - Quick start with 8-1-8 pattern (4 players, 8-1-8, 'Human')"
	@echo "  make play-3            - Start with 3 players, 8-1-8 pattern"
	@echo "  make play-6            - Start with 6 players, 1-8-1 pattern"
	@echo ""
	@echo "Development Commands:"
	@echo "  make test              - Run test suite"
	@echo "  make demo              - Show game features demo"
	@echo "  make check             - Run all checks (test + lint)"
	@echo "  make clean             - Clean up temporary files"
	@echo ""
	@echo "Utility Commands:"
	@echo "  make lint              - Check code style"
	@echo "  make format            - Format code (if black is installed)"
	@echo "  make install           - Install optional development tools"
	@echo "  make help              - Show this help message"
	@echo ""
	@echo "Examples:"
	@echo "  make quick             # Fastest way to start playing"
	@echo "  make quick8            # Quick start with 8-1-8 pattern"
	@echo "  make play-3            # 3-player game"
	@echo "  $(PYTHON) $(GAME) -p 5 -n 'Alice'  # Custom setup"

## Game Commands

# Interactive game start
play:
	@echo "Starting Romanian Whist..."
	$(PYTHON) $(GAME)

# Quick start with defaults
quick:
	@echo "Quick starting Romanian Whist (4 players, 1-8-1 pattern)..."
	$(PYTHON) $(GAME) --quick

# Quick start with 8-1-8 pattern
quick8:
	@echo "Quick starting Romanian Whist (4 players, 8-1-8 pattern)..."
	$(PYTHON) $(GAME) -p 4 -g 2 -n "Human"

# 3-player game with 8-1-8 pattern
play-3:
	@echo "Starting 3-player game with 8-1-8 pattern..."
	$(PYTHON) $(GAME) -p 3 -g 2

# 6-player game with 1-8-1 pattern
play-6:
	@echo "Starting 6-player game with 1-8-1 pattern..."
	$(PYTHON) $(GAME) -p 6 -g 1

## Development Commands

# Run test suite
test:
	@echo "Running test suite..."
	$(PYTHON) test_game.py

# Show demo
demo:
	@echo "Running game demo..."
	$(PYTHON) demo.py

# Run all checks
check: test lint
	@echo "All checks completed!"

# Basic linting using Python's built-in tools
lint:
	@echo "Checking code style..."
	@$(PYTHON) -m py_compile $(GAME) test_game.py demo.py || echo "Syntax check failed"
	@$(PYTHON) -c "import $(basename $(GAME) .py)" 2>/dev/null && echo "✓ Import check passed" || echo "✗ Import check failed"
	@echo "Basic lint check completed"

# Format code (if black is available)
format:
	@echo "Formatting code..."
	@if command -v black >/dev/null 2>&1; then \
		black *.py; \
		echo "Code formatted with black"; \
	else \
		echo "black not installed - run 'make install' or 'pip install black'"; \
	fi

# Install optional development tools
install:
	@echo "Installing optional development tools..."
	@pip install black pylint flake8 || echo "Failed to install some tools"

## Utility Commands

# Clean up temporary files
clean:
	@echo "Cleaning up temporary files..."
	@find . -name "*.pyc" -delete 2>/dev/null || true
	@find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
	@find . -name "*.pyo" -delete 2>/dev/null || true
	@find . -name ".pytest_cache" -type d -exec rm -rf {} + 2>/dev/null || true
	@rm -f .coverage 2>/dev/null || true
	@echo "Cleanup completed"

# Show game version and info
version:
	@echo "Romanian Whist v1.0"
	@$(PYTHON) $(GAME) --version 2>/dev/null || echo "Version: 1.0"

# Validate game works
validate: clean test
	@echo "Running validation..."
	@timeout 5 $(PYTHON) $(GAME) --quick >/dev/null 2>&1 && echo "✓ Game starts successfully" || echo "✗ Game startup issue"
	@echo "Validation completed"

# Development setup
dev-setup: install
	@echo "Setting up development environment..."
	@$(PYTHON) -c "print('Python version:', __import__('sys').version)"
	@echo "Development setup completed"

# Show project statistics
stats:
	@echo "Project Statistics"
	@echo "=================="
	@echo -n "Lines of code: "
	@wc -l *.py | tail -1 | awk '{print $$1}'
	@echo -n "Python files: "
	@ls -1 *.py | wc -l
	@echo -n "Total files: "
	@ls -1 | wc -l
	@echo "Main script: $(GAME)"
	@echo "Test script: test_game.py"
	@echo "Demo script: demo.py"