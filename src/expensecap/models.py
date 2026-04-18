"""Data models for expense entries."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True)
class Expense:
    """A single expense entry."""

    id: int | None = None
    amount: float = 0.0
    category: str = ""
    note: str = ""
    date: str = field(default_factory=lambda: date.today().isoformat())
    created_at: str = field(default_factory=lambda: date.today().isoformat())

    def __post_init__(self) -> None:
        if self.amount <= 0:
            raise ValueError(f"Amount must be positive, got {self.amount}")
        if not self.category.strip():
            raise ValueError("Category must not be empty")
        self._validate_date(self.date)
        self._validate_date(self.created_at)

    @staticmethod
    def _validate_date(date_str: str) -> None:
        try:
            date.fromisoformat(date_str)
        except ValueError:
            raise ValueError(f"Invalid date format: {date_str}. Expected YYYY-MM-DD")


@dataclass(frozen=True)
class CategorySummary:
    """Summary for a single category."""

    category: str
    count: int
    total: float

    @property
    def average(self) -> float:
        if self.count == 0:
            return 0.0
        return self.total / self.count


@dataclass(frozen=True)
class Report:
    """A report covering a date range."""

    start_date: str
    end_date: str
    categories: list[CategorySummary] = field(default_factory=list)

    @property
    def grand_total(self) -> float:
        return sum(c.total for c in self.categories)

    @property
    def total_count(self) -> int:
        return sum(c.count for c in self.categories)
