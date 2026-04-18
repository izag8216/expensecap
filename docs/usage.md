# Usage Guide

## Getting Started

### 1. Initialize

```bash
expensecap init
# Database initialized at ~/.expensecap/expenses.db
```

### 2. Log Expenses

Log expenses as you incur them throughout the day:

```bash
expensecap log -a 2980 -c software -n "Cursor Pro monthly"
expensecap log -a 15000 -c hosting -n "VPS April"
expensecap log -a 1200 -c supplies -n "Printer paper"
```

### 3. Review

Check your spending at any time:

```bash
# All categories
expensecap categories

# This year's report
expensecap report

# Specific month
expensecap report --month 2026-04
```

### 4. Export for Tax Filing

At tax time, export your data:

```bash
expensecap export --year 2026 --format csv -o expenses-2026.csv
expensecap export --year 2026 --format json -o expenses-2026.json
```

## Common Workflows

### Daily Expense Logging

Make it a habit to log right after purchasing:

```bash
# Quick log with minimal typing
expensecap log -a 500 -c meal -n "Lunch with client"
expensecap log -a 3500 -c transport -n "Train pass"
```

### Monthly Review

```bash
# Monthly summary
expensecap report --month 2026-04

# CSV for spreadsheet import
expensecap report --month 2026-04 --format csv > april.csv
```

### Fix Mistakes

```bash
# Check what you logged
expensecap categories

# Edit an entry (e.g., wrong amount)
expensecap edit 3 --amount 5000

# Delete a duplicate
expensecap delete 5
```

## Tips

- **Categories are auto-normalized** to lowercase: "Software" becomes "software"
- **Custom database location** for multi-device setups: `expensecap --db /shared/db.db init`
- **Pipe reports** to files: `expensecap report --format csv > report.csv`
- **Combine with other tools**: export JSON, process with `jq`
