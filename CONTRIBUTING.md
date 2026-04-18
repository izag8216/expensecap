# Contributing to expensecap

Thank you for your interest! Here's how to get started.

## Development Setup

```bash
# Clone and install
git clone https://github.com/izag8216/expensecap.git
cd expensecap
pip install -e ".[dev]"
```

## Development Workflow

1. Create a branch: `git checkout -b feature/your-feature`
2. Make changes
3. Run tests: `pytest`
4. Run linter: `ruff check src/ tests/`
5. Commit with conventional format: `feat:`, `fix:`, `docs:`, etc.
6. Push and open a Pull Request

## Coding Standards

- Python 3.10+ compatibility
- 100 character line length
- Type hints on all public functions
- Tests for all new functionality (80%+ coverage)

## Pull Request Checklist

- [ ] All tests pass (`pytest`)
- [ ] Linter passes (`ruff check`)
- [ ] New features have tests
- [ ] No secrets or credentials in code
- [ ] Documentation updated if needed

## Reporting Issues

Please include:
- Python version (`python --version`)
- expensecap version (`expensecap --version`)
- Steps to reproduce
- Expected vs actual behavior
