# Basic Example

This example walks through a typical expensecap session.

## Setup

```bash
pip install expensecap
expensecap init
```

## Log Some Expenses

```bash
# April expenses
expensecap log -a 2980 -c software -n "Cursor Pro" -d 2026-04-01
expensecap log -a 15000 -c hosting -n "VPS monthly" -d 2026-04-01
expensecap log -a 3500 -c equipment -n "USB-C hub" -d 2026-04-10
expensecap log -a 800 -c supplies -n "Notebooks" -d 2026-04-15
expensecap log -a 2980 -c software -n "Cursor Pro" -d 2026-05-01
```

## View Summary

```bash
expensecap categories
```

Output:

```
┏━━━━━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━┓
┃ Category   ┃ Count ┃        Total┃       Avg┃      %┃
┡━━━━━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━┩
│ software   │     2 │    5,960.00 │ 2,980.00 │ 52.6% │
│ hosting    │     1 │   15,000.00 │15,000.00 │ 36.2% │
│ equipment  │     1 │    3,500.00 │ 3,500.00 │  8.4% │
│ supplies   │     1 │      800.00 │   800.00 │  1.9% │
└────────────┴───────┴─────────────┴──────────┴───────┘
```

## Export

```bash
expensecap export --year 2026 --format csv -o expenses-2026.csv
# Exported 5 entries to expenses-2026.csv
```

## Edit and Delete

```bash
# Fix a typo in amount
expensecap edit 3 --amount 3800

# Remove a duplicate
expensecap delete 4 --force
```
