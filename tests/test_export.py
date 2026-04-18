"""Tests for expensecap export functionality."""

from __future__ import annotations

import json
from pathlib import Path

from expensecap.export import default_export_path, expenses_to_csv, expenses_to_json, export_to_file
from expensecap.models import Expense


def _make_expenses() -> list[Expense]:
    return [
        Expense(id=1, amount=2980.0, category="software", note="Cursor Pro", date="2026-04-18"),
        Expense(id=2, amount=15000.0, category="hosting", note="VPS April", date="2026-04-01"),
    ]


class TestExpensesToCsv:
    def test_csv_format(self) -> None:
        output = expenses_to_csv(_make_expenses())
        lines = output.strip().split("\n")
        assert lines[0].strip() == "id,date,category,amount,note"
        assert len(lines) == 3
        assert "1,2026-04-18,software,2980.00,Cursor Pro" in lines[1]

    def test_csv_empty(self) -> None:
        output = expenses_to_csv([])
        lines = output.strip().split("\n")
        assert len(lines) == 1


class TestExpensesToJson:
    def test_json_format(self) -> None:
        output = expenses_to_json(_make_expenses())
        data = json.loads(output)
        assert len(data) == 2
        assert data[0]["category"] == "software"
        assert data[0]["amount"] == 2980.0

    def test_json_empty(self) -> None:
        output = expenses_to_json([])
        assert json.loads(output) == []

    def test_unicode_note(self) -> None:
        expenses = [
            Expense(id=1, amount=100.0, category="test", note="VPS四月分", date="2026-04-01"),
        ]
        output = expenses_to_json(expenses)
        assert "VPS四月分" in output


class TestExportToFile:
    def test_writes_file(self, tmp_path: Path) -> None:
        out = tmp_path / "sub" / "test.csv"
        result = export_to_file("hello", out)
        assert result.read_text() == "hello"

    def test_default_path(self) -> None:
        path = default_export_path(2026, "csv")
        assert str(path) == "expensecap-export-2026.csv"

        path_json = default_export_path(2026, "json")
        assert str(path_json) == "expensecap-export-2026.json"
