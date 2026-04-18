"""Export expense data to CSV and JSON files."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path

from .models import Expense


def expenses_to_csv(expenses: list[Expense]) -> str:
    """Convert expenses to CSV string."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "date", "category", "amount", "note"])
    for exp in expenses:
        writer.writerow([exp.id, exp.date, exp.category, f"{exp.amount:.2f}", exp.note])
    return output.getvalue()


def expenses_to_json(expenses: list[Expense]) -> str:
    """Convert expenses to JSON string."""
    data = [
        {
            "id": exp.id,
            "date": exp.date,
            "category": exp.category,
            "amount": exp.amount,
            "note": exp.note,
            "created_at": exp.created_at,
        }
        for exp in expenses
    ]
    return json.dumps(data, indent=2, ensure_ascii=False)


def export_to_file(content: str, output_path: Path) -> Path:
    """Write content to file, creating parent directories as needed."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")
    return output_path


def default_export_path(year: int, fmt: str) -> Path:
    """Generate default export file path."""
    ext = "json" if fmt == "json" else "csv"
    return Path(f"expensecap-export-{year}.{ext}")
