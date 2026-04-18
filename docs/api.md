# API Reference

## Commands

### `expensecap init`

Initialize the expense database at `~/.expensecap/expenses.db`.

```bash
expensecap init
expensecap --db /custom/path.db init  # Custom database path
```

Output: `Database initialized at ~/.expensecap/expenses.db` or `Already initialized`.

---

### `expensecap log`

Log a new expense entry.

```bash
expensecap log -a AMOUNT -c CATEGORY [-n NOTE] [-d DATE]
```

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--amount`, `-a` | Yes | - | Positive number |
| `--category`, `-c` | Yes | - | Expense category |
| `--note`, `-n` | No | `""` | Optional description |
| `--date`, `-d` | No | Today | Date in YYYY-MM-DD format |

---

### `expensecap report`

Generate expense report for a date range.

```bash
expensecap report [-y YEAR] [-m MONTH] [--from DATE --to DATE] [--format FORMAT]
```

| Option | Description |
|--------|-------------|
| `--year`, `-y` | Report for a specific year |
| `--month`, `-m` | Report for a specific month (YYYY-MM) |
| `--from` / `--to` | Custom date range (YYYY-MM-DD) |
| `--format` | Output format: `table` (default), `csv`, `json` |

If no range specified, defaults to current year.

---

### `expensecap categories`

List all categories with expense count, total amount, average, and percentage.

```bash
expensecap categories
```

---

### `expensecap export`

Export expense data to a file.

```bash
expensecap export -y YEAR --format FORMAT [-o OUTPUT]
```

| Option | Required | Description |
|--------|----------|-------------|
| `--year`, `-y` | Yes | Year to export |
| `--format` | Yes | `csv` or `json` |
| `--output`, `-o` | No | Output file path (default: `./expensecap-export-YYYY.ext`) |

---

### `expensecap edit`

Edit an existing expense entry.

```bash
expensecap edit ENTRY_ID [-a AMOUNT] [-c CATEGORY] [-n NOTE] [-d DATE]
```

Only specified fields are updated. Shows before/after comparison.

---

### `expensecap delete`

Delete an expense entry.

```bash
expensecap delete ENTRY_ID [--force]
```

| Option | Description |
|--------|-------------|
| `--force`, `-f` | Skip confirmation prompt |

## Global Options

| Option | Description |
|--------|-------------|
| `--db PATH` | Use a custom database path |
| `--version` | Show version |
| `--help` | Show help |

## Database Schema

```sql
CREATE TABLE expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL NOT NULL CHECK(amount > 0),
    category TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    date TEXT NOT NULL,
    created_at TEXT NOT NULL
);
```

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Validation error (invalid amount, date, entry not found) |
