"""Tests for expensecap report generation."""

from __future__ import annotations

from expensecap.models import CategorySummary
from expensecap.report import build_report, format_csv, format_json, format_table


def _make_summaries() -> list[CategorySummary]:
    return [
        CategorySummary(category="hosting", count=3, total=45000.0),
        CategorySummary(category="software", count=5, total=14900.0),
    ]


class TestFormatTable:
    def test_with_data(self) -> None:
        report = build_report(_make_summaries(), "2026-01-01", "2026-12-31")
        output = format_table(report)
        assert "hosting" in output
        assert "software" in output
        assert "TOTAL" in output
        assert "59,900.00" in output

    def test_empty(self) -> None:
        report = build_report([], "2026-01-01", "2026-12-31")
        output = format_table(report)
        assert "No expenses" in output


class TestFormatCsv:
    def test_csv_output(self) -> None:
        output = format_csv(_make_summaries())
        lines = output.strip().split("\n")
        assert lines[0] == "category,count,total,average"
        assert len(lines) == 3
        # Sorted alphabetically
        assert lines[1].startswith("hosting")
        assert lines[2].startswith("software")

    def test_csv_empty(self) -> None:
        output = format_csv([])
        lines = output.strip().split("\n")
        assert len(lines) == 1  # header only


class TestFormatJson:
    def test_json_output(self) -> None:
        output = format_json(_make_summaries())
        assert '"category": "hosting"' in output
        assert '"category": "software"' in output
        assert output.startswith("[")
        assert output.endswith("]")

    def test_json_empty(self) -> None:
        output = format_json([])
        assert output == "[]"
