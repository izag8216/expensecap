"""CLI entry point for expensecap."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from . import __version__
from .database import Database
from .export import default_export_path, expenses_to_csv, expenses_to_json, export_to_file
from .report import build_report, format_csv, format_json

console = Console()


def _get_db(ctx: click.Context) -> Database:
    db_path = ctx.obj.get("db_path") if ctx.obj else None
    return Database(db_path) if db_path else Database()


def _date_range_from_year(year: int) -> tuple[str, str]:
    return f"{year}-01-01", f"{year}-12-31"


def _date_range_from_month(year_month: str) -> tuple[str, str]:
    parts = year_month.split("-")
    y, m = int(parts[0]), int(parts[1])
    if m == 12:
        return f"{y}-12-01", f"{y}-12-31"
    next_month = f"{y}-{m + 1:02d}-01"
    import datetime

    last_day = (datetime.date.fromisoformat(next_month) - datetime.timedelta(days=1)).day
    return f"{y}-{m:02d}-01", f"{y}-{m:02d}-{last_day:02d}"


@click.group()
@click.version_option(__version__, prog_name="expensecap")
@click.option("--db", "db_path", type=Path, help="Custom database path.")
@click.pass_context
def main(ctx: click.Context, db_path: Path | None) -> None:
    """Dead-simple offline expense tracker."""
    ctx.ensure_object(dict)
    if db_path:
        ctx.obj["db_path"] = db_path


@main.command()
@click.pass_context
def init(ctx: click.Context) -> None:
    """Initialize the expense database."""
    db = _get_db(ctx)
    created = db.initialize()
    if created:
        console.print(f"[green]Database initialized at {db.db_path}[/green]")
    else:
        console.print(f"[yellow]Already initialized at {db.db_path}[/yellow]")
    db.close()


@main.command()
@click.option("--amount", "-a", type=float, required=True, help="Expense amount (positive number).")
@click.option("--category", "-c", type=str, required=True, help="Expense category.")
@click.option("--note", "-n", type=str, default="", help="Optional note.")
@click.option("--date", "-d", "date_str", type=str, default=None,
              help="Date (YYYY-MM-DD). Defaults to today.")
@click.pass_context
def log(
    ctx: click.Context,
    amount: float,
    category: str,
    note: str,
    date_str: str | None,
) -> None:
    """Log a new expense entry."""
    if amount <= 0:
        console.print("[red]Error: Amount must be a positive number.[/red]")
        sys.exit(1)
    if not category.strip():
        console.print("[red]Error: Category must not be empty.[/red]")
        sys.exit(1)
    if date_str is None:
        date_str = date.today().isoformat()
    else:
        try:
            date.fromisoformat(date_str)
        except ValueError:
            console.print(f"[red]Error: Invalid date format: {date_str}. Use YYYY-MM-DD.[/red]")
            sys.exit(1)

    db = _get_db(ctx)
    db.ensure_initialized()
    entry_id = db.insert(amount, category, note, date_str)
    console.print(
        f"[green]Logged #{entry_id}:[/green] {amount:,.2f} "
        f"in [cyan]{category.lower().strip()}[/cyan]"
        f"{' (' + note + ')' if note else ''} on {date_str}"
    )
    db.close()


@main.command("report")
@click.option("--year", "-y", type=int, default=None, help="Report year (e.g. 2026).")
@click.option("--month", "-m", type=str, default=None, help="Report month (YYYY-MM).")
@click.option("--from", "from_date", type=str, default=None, help="Start date (YYYY-MM-DD).")
@click.option("--to", "to_date", type=str, default=None, help="End date (YYYY-MM-DD).")
@click.option("--format", "fmt", type=click.Choice(["table", "csv", "json"]), default="table")
@click.pass_context
def report_cmd(
    ctx: click.Context,
    year: int | None,
    month: str | None,
    from_date: str | None,
    to_date: str | None,
    fmt: str,
) -> None:
    """Generate expense report for a date range."""
    if year:
        start, end = _date_range_from_year(year)
    elif month:
        start, end = _date_range_from_month(month)
    elif from_date and to_date:
        start, end = from_date, to_date
    else:
        year = date.today().year
        start, end = _date_range_from_year(year)

    db = _get_db(ctx)
    db.ensure_initialized()
    summaries = db.category_summaries(start, end)
    db.close()

    if fmt == "table":
        report = build_report(summaries, start, end)
        console.print(f"\n[bold]Expense Report: {start} to {end}[/bold]\n")
        if summaries:
            table = Table(show_header=True, header_style="bold cyan")
            table.add_column("Category", style="cyan")
            table.add_column("Count", justify="right")
            table.add_column("Total", justify="right", style="green")
            table.add_column("%", justify="right")
            grand = report.grand_total
            for cat in summaries:
                pct = (cat.total / grand * 100) if grand > 0 else 0.0
                table.add_row(
                    cat.category,
                    str(cat.count),
                    f"{cat.total:,.2f}",
                    f"{pct:.1f}%",
                )
            table.add_row(
                "[bold]TOTAL[/bold]",
                f"[bold]{report.total_count}[/bold]",
                f"[bold]{grand:,.2f}[/bold]",
                "",
                style="bold",
            )
            console.print(table)
        else:
            console.print("[yellow]No expenses found in this period.[/yellow]")
    elif fmt == "csv":
        click.echo(format_csv(summaries))
    else:
        click.echo(format_json(summaries))


@main.command()
@click.pass_context
def categories(ctx: click.Context) -> None:
    """List all categories with totals."""
    db = _get_db(ctx)
    db.ensure_initialized()
    summaries = db.category_summaries()
    db.close()

    if not summaries:
        console.print("[yellow]No expenses logged yet.[/yellow]")
        return

    grand = sum(s.total for s in summaries)
    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("Category", style="cyan")
    table.add_column("Count", justify="right")
    table.add_column("Total", justify="right", style="green")
    table.add_column("Avg", justify="right")
    table.add_column("%", justify="right")
    for cat in summaries:
        pct = (cat.total / grand * 100) if grand > 0 else 0.0
        table.add_row(
            cat.category,
            str(cat.count),
            f"{cat.total:,.2f}",
            f"{cat.average:,.2f}",
            f"{pct:.1f}%",
        )
    console.print(table)


@main.command()
@click.option("--year", "-y", type=int, required=True, help="Year to export.")
@click.option("--format", "fmt", type=click.Choice(["json", "csv"]),
              required=True, help="Export format.")
@click.option("--output", "-o", type=Path, default=None, help="Output file path.")
@click.pass_context
def export(
    ctx: click.Context,
    year: int,
    fmt: str,
    output: Path | None,
) -> None:
    """Export expense data to a file."""
    start, end = _date_range_from_year(year)
    db = _get_db(ctx)
    db.ensure_initialized()
    expenses = db.query(start, end)
    db.close()

    if not expenses:
        console.print(f"[yellow]No expenses found for {year}.[/yellow]")
        return

    if output is None:
        output = default_export_path(year, fmt)

    if fmt == "json":
        content = expenses_to_json(expenses)
    else:
        content = expenses_to_csv(expenses)

    export_to_file(content, output)
    console.print(f"[green]Exported {len(expenses)} entries to {output}[/green]")


@main.command()
@click.argument("entry_id", type=int)
@click.option("--amount", "-a", type=float, default=None, help="New amount.")
@click.option("--category", "-c", type=str, default=None, help="New category.")
@click.option("--note", "-n", type=str, default=None, help="New note.")
@click.option("--date", "-d", "date_str", type=str, default=None, help="New date (YYYY-MM-DD).")
@click.pass_context
def edit(
    ctx: click.Context,
    entry_id: int,
    amount: float | None,
    category: str | None,
    note: str | None,
    date_str: str | None,
) -> None:
    """Edit an existing expense entry."""
    if date_str is not None:
        try:
            date.fromisoformat(date_str)
        except ValueError:
            console.print(f"[red]Error: Invalid date format: {date_str}. Use YYYY-MM-DD.[/red]")
            sys.exit(1)

    db = _get_db(ctx)
    db.ensure_initialized()
    before = db.get_by_id(entry_id)
    if before is None:
        console.print(f"[red]Error: Entry #{entry_id} not found.[/red]")
        db.close()
        sys.exit(1)

    updates: dict = {}
    if amount is not None:
        if amount <= 0:
            console.print("[red]Error: Amount must be positive.[/red]")
            db.close()
            sys.exit(1)
        updates["amount"] = amount
    if category is not None:
        updates["category"] = category
    if note is not None:
        updates["note"] = note
    if date_str is not None:
        updates["date"] = date_str

    if not updates:
        console.print("[yellow]No changes specified.[/yellow]")
        db.close()
        return

    after = db.update(entry_id, **updates)
    db.close()

    console.print("[bold]Updated #[/bold]" + str(entry_id))
    if before.amount != (after.amount if after else before.amount):
        console.print(f"  amount: {before.amount:,.2f} -> {after.amount:,.2f}" if after else "")
    if before.category != (after.category if after else before.category):
        console.print(f"  category: {before.category} -> {after.category}" if after else "")
    if before.note != (after.note if after else before.note):
        console.print(f"  note: {before.note} -> {after.note}" if after else "")
    if before.date != (after.date if after else before.date):
        console.print(f"  date: {before.date} -> {after.date}" if after else "")
    console.print("[green]Done.[/green]")


@main.command()
@click.argument("entry_id", type=int)
@click.option("--force", "-f", is_flag=True, help="Skip confirmation prompt.")
@click.pass_context
def delete(ctx: click.Context, entry_id: int, force: bool) -> None:
    """Delete an expense entry."""
    db = _get_db(ctx)
    db.ensure_initialized()
    entry = db.get_by_id(entry_id)
    if entry is None:
        console.print(f"[red]Error: Entry #{entry_id} not found.[/red]")
        db.close()
        sys.exit(1)

    if not force:
        console.print(
            f"  #{entry.id}: {entry.amount:,.2f} in {entry.category}"
            f"{' (' + entry.note + ')' if entry.note else ''} on {entry.date}"
        )
        if not click.confirm("Delete this entry?"):
            console.print("[yellow]Cancelled.[/yellow]")
            db.close()
            return

    deleted = db.delete(entry_id)
    db.close()
    if deleted:
        console.print(
            f"[green]Deleted #{deleted.id}:[/green] {deleted.amount:,.2f} "
            f"in {deleted.category}"
        )


if __name__ == "__main__":
    main()
