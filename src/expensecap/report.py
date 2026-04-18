"""Report generation for expensecap."""

from __future__ import annotations

from .models import CategorySummary, Report


def build_report(
    categories: list[CategorySummary],
    start_date: str,
    end_date: str,
) -> Report:
    """Build a report from category summaries."""
    return Report(
        start_date=start_date,
        end_date=end_date,
        categories=categories,
    )


def format_table(report: Report) -> str:
    """Format a report as a plain-text table."""
    if not report.categories:
        return "No expenses found in this period."

    lines: list[str] = []
    grand = report.grand_total

    lines.append(f"{'Category':<20} {'Count':>6} {'Total':>12} {'%':>6}")
    lines.append("-" * 46)
    for cat in report.categories:
        pct = (cat.total / grand * 100) if grand > 0 else 0.0
        lines.append(f"{cat.category:<20} {cat.count:>6} {cat.total:>12,.2f} {pct:>5.1f}%")
    lines.append("-" * 46)
    lines.append(f"{'TOTAL':<20} {report.total_count:>6} {grand:>12,.2f}")
    return "\n".join(lines)


def format_csv(categories: list[CategorySummary]) -> str:
    """Format category summaries as CSV."""
    lines = ["category,count,total,average"]
    for cat in sorted(categories, key=lambda c: c.category):
        lines.append(f"{cat.category},{cat.count},{cat.total:.2f},{cat.average:.2f}")
    return "\n".join(lines)


def format_json(categories: list[CategorySummary]) -> str:
    """Format category summaries as JSON array."""
    if not categories:
        return "[]"
    items = []
    for cat in sorted(categories, key=lambda c: c.category):
        items.append(
            f'  {{"category": "{cat.category}", "count": {cat.count}, '
            f'"total": {cat.total:.2f}, "average": {cat.average:.2f}}}'
        )
    return "[\n" + ",\n".join(items) + "\n]"
