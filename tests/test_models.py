"""Tests for expensecap models."""

from __future__ import annotations

import pytest

from expensecap.models import CategorySummary, Expense, Report


class TestExpense:
    def test_valid_expense(self) -> None:
        exp = Expense(
            id=1, amount=2980.0, category="software",
            note="Cursor Pro", date="2026-04-18",
        )
        assert exp.amount == 2980.0
        assert exp.category == "software"

    def test_default_date_is_today(self) -> None:
        from datetime import date

        exp = Expense(amount=100.0, category="test")
        assert exp.date == date.today().isoformat()

    def test_negative_amount_raises(self) -> None:
        with pytest.raises(ValueError, match="positive"):
            Expense(amount=-100.0, category="test")

    def test_zero_amount_raises(self) -> None:
        with pytest.raises(ValueError, match="positive"):
            Expense(amount=0.0, category="test")

    def test_empty_category_raises(self) -> None:
        with pytest.raises(ValueError, match="empty"):
            Expense(amount=100.0, category="  ")

    def test_invalid_date_raises(self) -> None:
        with pytest.raises(ValueError, match="Invalid date"):
            Expense(amount=100.0, category="test", date="not-a-date")

    def test_frozen(self) -> None:
        exp = Expense(amount=100.0, category="test")
        with pytest.raises(AttributeError):
            exp.amount = 200.0  # type: ignore[misc]


class TestCategorySummary:
    def test_average(self) -> None:
        cs = CategorySummary(category="software", count=4, total=10000.0)
        assert cs.average == 2500.0

    def test_average_zero_count(self) -> None:
        cs = CategorySummary(category="empty", count=0, total=0.0)
        assert cs.average == 0.0


class TestReport:
    def test_grand_total(self) -> None:
        cats = [
            CategorySummary(category="a", count=2, total=500.0),
            CategorySummary(category="b", count=1, total=300.0),
        ]
        report = Report(start_date="2026-01-01", end_date="2026-12-31", categories=cats)
        assert report.grand_total == 800.0
        assert report.total_count == 3

    def test_empty_report(self) -> None:
        report = Report(start_date="2026-01-01", end_date="2026-12-31")
        assert report.grand_total == 0.0
        assert report.total_count == 0
