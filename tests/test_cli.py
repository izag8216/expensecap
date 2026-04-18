"""Integration tests for expensecap CLI commands."""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from expensecap.cli import main


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "cli_test.db"


class TestInit:
    def test_init_creates_db(self, runner: CliRunner, db_path: Path) -> None:
        result = runner.invoke(main, ["--db", str(db_path), "init"])
        assert result.exit_code == 0
        assert "initialized" in result.output.lower()
        assert db_path.exists()

    def test_init_idempotent(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        result = runner.invoke(main, ["--db", str(db_path), "init"])
        assert "already" in result.output.lower()


class TestLog:
    def test_log_basic(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        result = runner.invoke(
            main,
            ["--db", str(db_path), "log", "-a", "2980", "-c", "software", "-n", "Cursor Pro"],
        )
        assert result.exit_code == 0
        assert "2,980" in result.output
        assert "software" in result.output

    def test_log_with_date(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        result = runner.invoke(
            main,
            ["--db", str(db_path), "log", "-a", "100", "-c", "test", "-d", "2026-03-15"],
        )
        assert result.exit_code == 0
        assert "2026-03-15" in result.output

    def test_log_negative_amount(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        result = runner.invoke(
            main,
            ["--db", str(db_path), "log", "-a", "-100", "-c", "test"],
        )
        assert result.exit_code != 0

    def test_log_invalid_date(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        result = runner.invoke(
            main,
            ["--db", str(db_path), "log", "-a", "100", "-c", "test", "-d", "bad-date"],
        )
        assert result.exit_code != 0


class TestCategories:
    def test_categories_with_data(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        runner.invoke(main, ["--db", str(db_path), "log", "-a", "1000", "-c", "software"])
        runner.invoke(main, ["--db", str(db_path), "log", "-a", "2000", "-c", "hosting"])
        result = runner.invoke(main, ["--db", str(db_path), "categories"])
        assert result.exit_code == 0
        assert "software" in result.output
        assert "hosting" in result.output

    def test_categories_empty(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        result = runner.invoke(main, ["--db", str(db_path), "categories"])
        assert "no expenses" in result.output.lower()


class TestReport:
    def test_report_year(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        runner.invoke(main, ["--db", str(db_path), "log", "-a", "1000", "-c", "software"])
        result = runner.invoke(main, ["--db", str(db_path), "report", "-y", "2026"])
        assert result.exit_code == 0
        assert "software" in result.output

    def test_report_csv(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        runner.invoke(main, ["--db", str(db_path), "log", "-a", "1000", "-c", "software"])
        result = runner.invoke(
            main, ["--db", str(db_path), "report", "-y", "2026", "--format", "csv"]
        )
        assert result.exit_code == 0
        assert "category,count,total" in result.output

    def test_report_json(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        runner.invoke(main, ["--db", str(db_path), "log", "-a", "1000", "-c", "software"])
        result = runner.invoke(
            main, ["--db", str(db_path), "report", "-y", "2026", "--format", "json"]
        )
        assert result.exit_code == 0
        assert '"category"' in result.output

    def test_report_month(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        runner.invoke(
            main, ["--db", str(db_path), "log", "-a", "1000", "-c", "software", "-d", "2026-04-15"]
        )
        result = runner.invoke(main, ["--db", str(db_path), "report", "-m", "2026-04"])
        assert result.exit_code == 0
        assert "software" in result.output

    def test_report_date_range(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        runner.invoke(
            main, ["--db", str(db_path), "log", "-a", "1000", "-c", "software", "-d", "2026-04-15"]
        )
        result = runner.invoke(
            main,
            ["--db", str(db_path), "report", "--from", "2026-04-01", "--to", "2026-04-30"],
        )
        assert result.exit_code == 0


class TestExport:
    def test_export_csv(self, runner: CliRunner, db_path: Path, tmp_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        runner.invoke(main, ["--db", str(db_path), "log", "-a", "1000", "-c", "software"])
        out = tmp_path / "export.csv"
        result = runner.invoke(
            main,
            ["--db", str(db_path), "export", "-y", "2026", "--format", "csv", "-o", str(out)],
        )
        assert result.exit_code == 0
        assert out.exists()
        content = out.read_text()
        assert "software" in content

    def test_export_json(self, runner: CliRunner, db_path: Path, tmp_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        runner.invoke(main, ["--db", str(db_path), "log", "-a", "1000", "-c", "software"])
        out = tmp_path / "export.json"
        result = runner.invoke(
            main,
            ["--db", str(db_path), "export", "-y", "2026", "--format", "json", "-o", str(out)],
        )
        assert result.exit_code == 0
        assert out.exists()

    def test_export_empty_year(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        result = runner.invoke(
            main, ["--db", str(db_path), "export", "-y", "2025", "--format", "csv"]
        )
        assert "no expenses" in result.output.lower()


class TestEdit:
    def test_edit_amount(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        runner.invoke(main, ["--db", str(db_path), "log", "-a", "1000", "-c", "software"])
        result = runner.invoke(
            main, ["--db", str(db_path), "edit", "1", "-a", "2000"]
        )
        assert result.exit_code == 0
        assert "Updated" in result.output

    def test_edit_nonexistent(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        result = runner.invoke(
            main, ["--db", str(db_path), "edit", "999", "-a", "2000"]
        )
        assert result.exit_code != 0

    def test_edit_no_changes(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        runner.invoke(main, ["--db", str(db_path), "log", "-a", "1000", "-c", "software"])
        result = runner.invoke(main, ["--db", str(db_path), "edit", "1"])
        assert "no changes" in result.output.lower()


class TestDelete:
    def test_delete_with_force(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        runner.invoke(main, ["--db", str(db_path), "log", "-a", "1000", "-c", "software"])
        result = runner.invoke(
            main, ["--db", str(db_path), "delete", "1", "--force"]
        )
        assert result.exit_code == 0
        assert "Deleted" in result.output

    def test_delete_with_confirm_yes(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        runner.invoke(main, ["--db", str(db_path), "log", "-a", "1000", "-c", "software"])
        result = runner.invoke(
            main, ["--db", str(db_path), "delete", "1"], input="y\n"
        )
        assert result.exit_code == 0

    def test_delete_with_confirm_no(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        runner.invoke(main, ["--db", str(db_path), "log", "-a", "1000", "-c", "software"])
        result = runner.invoke(
            main, ["--db", str(db_path), "delete", "1"], input="n\n"
        )
        assert "cancelled" in result.output.lower()

    def test_delete_nonexistent(self, runner: CliRunner, db_path: Path) -> None:
        runner.invoke(main, ["--db", str(db_path), "init"])
        result = runner.invoke(
            main, ["--db", str(db_path), "delete", "999", "--force"]
        )
        assert result.exit_code != 0
