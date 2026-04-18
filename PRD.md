# PRD: expensecap -- Offline Expense Tracker

> Version: 0.1.0 | Status: Draft | License: MIT

## Problem Statement

Freelancers and solopreneurs must track business expenses for tax filing. All existing solutions fall into two camps: (1) GUI apps or cloud SaaS (Expensify, Wave, QuickBooks) requiring internet, accounts, and subscriptions, or (2) double-entry bookkeeping CLI tools (ledger, hledger) that demand accounting knowledge. There is no dead-simple, offline CLI tool that lets a freelancer log an expense in 2 seconds and get a tax-ready summary.

## Solution Overview

**expensecap** is a zero-config, offline-first CLI expense tracker. One command to log, one command to report. SQLite storage, no external API, no accounting jargon. Built for the freelancer who just needs "how much did I spend on X this year?" at tax time.

```
expensecap log --amount 2980 --category software --note "Cursor Pro"
expensecap log --amount 15000 --category hosting --note "VPS April"
expensecap report --year 2026 --format csv
expensecap categories
expensecap export --year 2026 --format json
```

## Architecture

### System Diagram

```
User CLI (click)
    │
    ├── log ──────► Database (SQLite) ──► Acknowledgment
    ├── report ──► Database ──► Report Engine ──► Table / CSV / JSON
    ├── categories ► Database ──► Category Summary ──► Table
    ├── export ──► Database ──► Export Engine ──► JSON / CSV file
    ├── delete ──► Database ──► Confirmation
    ├── edit ─────► Database ──► Acknowledgment
    └── init ─────► Database ──► Schema creation
```

### Directory Structure

```
expensecap/
├── src/expensecap/
│   ├── __init__.py          # Package init, version
│   ├── cli.py               # Click CLI entry point (all commands)
│   ├── database.py          # SQLite CRUD operations
│   ├── models.py            # Data models (dataclasses)
│   ├── report.py            # Report generation (category totals, date ranges)
│   └── export.py            # CSV/JSON export
├── tests/
│   ├── conftest.py          # Shared fixtures (temp DB)
│   ├── test_cli.py          # CLI integration tests
│   ├── test_database.py     # Database CRUD tests
│   ├── test_report.py       # Report generation tests
│   └── test_export.py       # Export format tests
├── docs/
│   ├── api.md               # Full command reference
│   └── usage.md             # Usage guide with examples
├── examples/
│   └── basic/
│       └── README.md        # Quick-start walkthrough
├── .github/
│   ├── workflows/ci.yml
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   └── PULL_REQUEST_TEMPLATE.md
├── pyproject.toml
├── README.md                # English (primary)
├── README.ja.md             # Japanese
├── LICENSE                  # MIT
├── CONTRIBUTING.md
├── CHANGELOG.md
├── THIRD_PARTY_LICENSES.md
└── .gitignore
```

### Technology Choices

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Language | Python 3.10+ | Target user base; sqlite3 in stdlib |
| CLI framework | click 8.x | Argparse is verbose; click provides decorators, help auto-gen, type validation |
| Database | sqlite3 (stdlib) | Zero config, single-file, portable, no server |
| Table display | rich 13.x | Beautiful terminal tables for reports, minimal dependency |
| Data models | dataclasses (stdlib) | Lightweight, no pydantic overhead for this scope |
| Export formats | csv, json (stdlib) | Tax software imports; no extra deps |
| Testing | pytest + pytest-cov | Standard Python testing |
| Linting | ruff | Fast, modern Python linter |

### Project Type

**CLI Tool** -- Binary entry point via `pyproject.toml [project.scripts]`.

## Feature Specifications

### F1: `init` -- Initialize Database

**Description:** Create the SQLite database and schema in `~/.expensecap/expenses.db`.

| Aspect | Detail |
|--------|--------|
| Command | `expensecap init` |
| Behavior | Creates `~/.expensecap/` directory and `expenses.db` with `expenses` table |
| Idempotent | Yes -- if DB exists, reports "Already initialized" |
| DB Schema | `expenses(id INTEGER PRIMARY KEY, amount REAL NOT NULL, category TEXT NOT NULL, note TEXT, date TEXT NOT NULL, created_at TEXT NOT NULL)` |

**Acceptance Criteria:**
- AC1: Running `init` creates `~/.expensecap/expenses.db` with correct schema
- AC2: Running `init` again prints "Already initialized" and does not modify existing data
- AC3: Database file permissions are user-read/write only (0o600)

### F2: `log` -- Add Expense Entry

**Description:** Log a single expense entry with amount, category, optional note and date.

| Aspect | Detail |
|--------|--------|
| Command | `expensecap log --amount <float> --category <str> [--note <str>] [--date <YYYY-MM-DD>]` |
| Default date | Today (if `--date` omitted) |
| Amount validation | Must be positive float |
| Category normalization | Lowercase, stripped |
| Output | Confirmation with entry ID and formatted details |

**Acceptance Criteria:**
- AC1: Logs expense with all fields, returns confirmation with entry ID
- AC2: Default date is today when `--date` omitted
- AC3: Rejects negative or zero amounts with clear error message
- AC4: Category is normalized to lowercase

### F3: `report` -- Date-Range Summary

**Description:** Generate a summary report of expenses within a date range.

| Aspect | Detail |
|--------|--------|
| Command | `expensecap report [--year <int>] [--month <YYYY-MM>] [--from <YYYY-MM-DD> --to <YYYY-MM-DD>] [--format table\|csv\|json]` |
| Default | Current year if no range specified |
| Output | Category totals + grand total (table), or CSV/JSON |
| Sorting | By category alphabetical |

**Acceptance Criteria:**
- AC1: `--year 2026` shows all 2026 expenses grouped by category with totals
- AC2: `--month 2026-04` shows April 2026 only
- AC3: `--from` + `--to` allows arbitrary date ranges
- AC4: `--format csv` outputs CSV to stdout (date,category,amount,note)
- AC5: `--format json` outputs JSON array to stdout

### F4: `categories` -- List Categories

**Description:** List all used categories with their expense counts and totals.

| Aspect | Detail |
|--------|--------|
| Command | `expensecap categories` |
| Output | Rich table: category, count, total amount, percentage |

**Acceptance Criteria:**
- AC1: Displays all categories with count, total, and percentage of grand total
- AC2: Sorted by total amount descending
- AC3: Empty database shows "No expenses logged yet"

### F5: `export` -- Export Data

**Description:** Export expense data to a file for tax software or spreadsheet import.

| Aspect | Detail |
|--------|--------|
| Command | `expensecap export --year <int> --format <json\|csv> [--output <path>]` |
| Default output | `./expensecap-export-YYYY.ext` |
| JSON format | Array of expense objects |
| CSV format | Header row + data rows |

**Acceptance Criteria:**
- AC1: `--format json` writes valid JSON array to file
- AC2: `--format csv` writes CSV with header row
- AC3: `--output` overrides default filename
- AC4: Exports only expenses within specified year

### F6: `edit` -- Edit Entry

**Description:** Modify an existing expense entry by ID.

| Aspect | Detail |
|--------|--------|
| Command | `expensecap edit <id> [--amount <float>] [--category <str>] [--note <str>] [--date <YYYY-MM-DD>]` |
| Behavior | Updates only specified fields; unspecified fields unchanged |
| Output | Before/after comparison |

**Acceptance Criteria:**
- AC1: Updates only specified fields, leaves others unchanged
- AC2: Invalid ID returns clear "Entry not found" error
- AC3: Shows before/after diff on success

### F7: `delete` -- Delete Entry

**Description:** Delete an expense entry by ID.

| Aspect | Detail |
|--------|--------|
| Command | `expensecap delete <id> [--force]` |
| Behavior | Prompts for confirmation unless `--force` |
| Output | Confirmation with deleted entry details |

**Acceptance Criteria:**
- AC1: Prompts "Are you sure?" before deleting (unless `--force`)
- AC2: Shows deleted entry details on success
- AC3: Invalid ID returns "Entry not found" error

## Testing Strategy

| Layer | Framework | Target | Scope |
|-------|-----------|--------|-------|
| Unit | pytest | 80%+ | database.py, models.py, report.py, export.py |
| Integration | pytest (CliRunner) | All CLI commands | End-to-end CLI invocations |
| Edge cases | pytest | Critical paths | Negative amounts, empty DB, date boundaries, unicode notes |

Coverage target: 80%+ (enforced in CI via `--cov-fail-under=80`).

## CI/CD Pipeline

**GitHub Actions** (`ci.yml`):
- Trigger: push to main, PR to main
- Matrix: Python 3.10, 3.11, 3.12
- Steps: ruff check → pytest --cov → build check (python -m build)

## Milestones

| Milestone | Scope | Effort | Done Criteria |
|-----------|-------|--------|---------------|
| M1: Scaffold + Models | Project structure, pyproject.toml, models.py, .gitignore, LICENSE | S | `pip install -e .` succeeds, `import expensecap` works |
| M2: Database Layer | database.py (init, CRUD), schema migration | S | All database unit tests pass |
| M3: Core Commands (log, categories) | cli.py log + categories, CLI integration tests | M | `expensecap log` and `expensecap categories` work end-to-end |
| M4: Report + Export | report.py, export.py, cli.py report + export | M | Report and export commands work with CSV/JSON output |
| M5: Edit + Delete | cli.py edit + delete with confirmation | S | Edit/delete work, confirmation prompts tested |
| M6: Docs + CI + Polish | README.md, README.ja.md, CONTRIBUTING.md, ci.yml, examples, CHANGELOG | M | CI passes, README renders correctly, examples run |

## Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| SQLite locking on concurrent access | Low | Medium | Single-user CLI; document single-process usage |
| Rich dependency adds weight | Low | Low | Rich is widely used (~50k stars); acceptable for CLI UX |
| Date parsing edge cases | Medium | Medium | Strict ISO 8601 (YYYY-MM-DD) only; clear error on invalid |
| Data loss from delete command | Medium | High | Confirmation prompt + `--force` flag; no bulk delete in v0.1 |

## Out of Scope (v0.1)

- Multi-currency support
- Budget limits / alerts
- Receipt image storage
- Cloud sync or backup
- Recurring expense templates
- Multi-user or shared databases
- Double-entry bookkeeping
- Tax calculation (integrates with taxhead, but not included)
- GUI or TUI interface

## Dependency License Audit

| Package | Version | License | Conflicts |
|---------|---------|---------|-----------|
| click | >=8.1 | BSD-3-Clause | None |
| rich | >=13.0 | MIT | None |
| pytest | >=7.0 | MIT | None (dev only) |
| pytest-cov | >=4.0 | MIT | None (dev only) |
| ruff | >=0.1 | MIT | None (dev only) |

All dependencies are MIT or BSD-3-Clause compatible. No GPL/AGPL conflicts.
