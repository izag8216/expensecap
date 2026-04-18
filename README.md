[![header](https://capsule-render.vercel.app/api?section=header&type=soft&color=0:1B5E20,100:4CAF50&fontColor=FFFFFF&height=220&fontSize=55&fontAlignY=42&desc=Dead-simple+offline+expense+tracker+CLI&descSize=20&descAlignY=62&descAlign=center&text=expensecap)](https://github.com/izag8216/expensecap)

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-64%20passing-brightgreen?style=flat-square)](tests/)
[![Coverage](https://img.shields.io/badge/Coverage-94%25-brightgreen?style=flat-square)](tests/)

**[日本語](README.ja.md)**

Dead-simple offline expense tracker for freelancers and solopreneurs. Log expenses in 2 seconds, get tax-ready summaries. No cloud, no accounts, no accounting jargon.

## Features

- **One-command logging** -- `expensecap log -a 2980 -c software -n "Cursor Pro"`
- **Category summaries** -- instant totals by category with percentages
- **Date range reports** -- by year, month, or custom range
- **Export** -- CSV and JSON for tax software or spreadsheets
- **Edit & delete** -- full CRUD with confirmation prompts
- **Zero config** -- SQLite database at `~/.expensecap/expenses.db`
- **Fully offline** -- no internet, no API, no tracking

## Installation

```bash
pip install expensecap
```

Or with [pipx](https://pypa.github.io/pipx/) (recommended for CLI tools):

```bash
pipx install expensecap
```

Or from source:

```bash
git clone https://github.com/izag8216/expensecap.git
cd expensecap
pip install -e .
```

## Quick Start

```bash
# Initialize (creates ~/.expensecap/expenses.db)
expensecap init

# Log expenses
expensecap log --amount 2980 --category software --note "Cursor Pro"
expensecap log --amount 15000 --category hosting --note "VPS April"
expensecap log -a 2500 -c equipment -n "USB hub" -d 2026-04-15

# View categories
expensecap categories

# Year report
expensecap report --year 2026

# Monthly report
expensecap report --month 2026-04

# Export for tax filing
expensecap export --year 2026 --format csv
expensecap export --year 2026 --format json --output my-expenses.json

# Edit an entry
expensecap edit 1 --amount 3500

# Delete an entry
expensecap delete 2          # with confirmation
expensecap delete 2 --force  # skip confirmation
```

## Commands

| Command | Description |
|---------|-------------|
| `init` | Initialize the expense database |
| `log` | Log a new expense entry |
| `report` | Generate expense report for a date range |
| `categories` | List all categories with totals |
| `export` | Export expenses to CSV or JSON file |
| `edit` | Edit an existing expense entry |
| `delete` | Delete an expense entry |

## Report Formats

### Table (default)

```
Expense Report: 2026-01-01 to 2026-12-31

Category             Count        Total      %
----------------------------------------------
hosting                  1   15,000.00  83.4%
software                 1    2,980.00  16.6%
----------------------------------------------
TOTAL                    2   17,980.00
```

### CSV

```bash
expensecap report --year 2026 --format csv
```

### JSON

```bash
expensecap report --year 2026 --format json
```

## Database

Data is stored in SQLite at `~/.expensecap/expenses.db`. To use a custom path:

```bash
expensecap --db /path/to/custom.db init
```

## Development

```bash
# Setup
pip install -e ".[dev]"

# Run tests
pytest

# Lint
ruff check src/ tests/

# Build
python -m build
```

## License

[MIT](LICENSE) - Free for personal and commercial use.
