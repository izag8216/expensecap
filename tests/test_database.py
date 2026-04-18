"""Tests for expensecap database operations."""

from __future__ import annotations

from pathlib import Path

from expensecap.database import Database


class TestInitialize:
    def test_creates_db(self, tmp_path: Path) -> None:
        db = Database(tmp_path / "new.db")
        assert db.initialize() is True
        assert (tmp_path / "new.db").exists()
        db.close()

    def test_idempotent(self, tmp_db: Database) -> None:
        assert tmp_db.initialize() is False

    def test_db_file_permissions(self, tmp_path: Path) -> None:
        db = Database(tmp_path / "perm.db")
        db.initialize()
        import os

        mode = os.stat(str(tmp_path / "perm.db")).st_mode & 0o777
        assert mode == 0o600
        db.close()


class TestInsertAndGet:
    def test_insert_and_retrieve(self, tmp_db: Database) -> None:
        eid = tmp_db.insert(2980.0, "software", "Cursor Pro", "2026-04-18")
        assert eid == 1
        entry = tmp_db.get_by_id(eid)
        assert entry is not None
        assert entry.amount == 2980.0
        assert entry.category == "software"
        assert entry.note == "Cursor Pro"
        assert entry.date == "2026-04-18"

    def test_category_normalized(self, tmp_db: Database) -> None:
        eid = tmp_db.insert(100.0, "  SOFTWARE  ", "test", "2026-04-18")
        entry = tmp_db.get_by_id(eid)
        assert entry is not None
        assert entry.category == "software"

    def test_get_nonexistent(self, tmp_db: Database) -> None:
        assert tmp_db.get_by_id(999) is None


class TestUpdate:
    def test_update_amount(self, tmp_db: Database) -> None:
        eid = tmp_db.insert(100.0, "test", "note", "2026-04-18")
        updated = tmp_db.update(eid, amount=200.0)
        assert updated is not None
        assert updated.amount == 200.0
        assert updated.category == "test"  # unchanged

    def test_update_category(self, tmp_db: Database) -> None:
        eid = tmp_db.insert(100.0, "old", "note", "2026-04-18")
        updated = tmp_db.update(eid, category="NEW")
        assert updated is not None
        assert updated.category == "new"

    def test_update_nonexistent(self, tmp_db: Database) -> None:
        assert tmp_db.update(999, amount=100.0) is None


class TestDelete:
    def test_delete_existing(self, tmp_db: Database) -> None:
        eid = tmp_db.insert(100.0, "test", "note", "2026-04-18")
        deleted = tmp_db.delete(eid)
        assert deleted is not None
        assert deleted.id == eid
        assert tmp_db.get_by_id(eid) is None

    def test_delete_nonexistent(self, tmp_db: Database) -> None:
        assert tmp_db.delete(999) is None


class TestQuery:
    def test_query_all(self, tmp_db: Database) -> None:
        tmp_db.insert(100.0, "a", "", "2026-04-01")
        tmp_db.insert(200.0, "b", "", "2026-04-15")
        results = tmp_db.query()
        assert len(results) == 2

    def test_query_date_range(self, tmp_db: Database) -> None:
        tmp_db.insert(100.0, "a", "", "2026-01-15")
        tmp_db.insert(200.0, "b", "", "2026-06-15")
        results = tmp_db.query(start_date="2026-01-01", end_date="2026-03-31")
        assert len(results) == 1
        assert results[0].category == "a"

    def test_query_by_category(self, tmp_db: Database) -> None:
        tmp_db.insert(100.0, "software", "", "2026-04-01")
        tmp_db.insert(200.0, "hosting", "", "2026-04-15")
        results = tmp_db.query(category="software")
        assert len(results) == 1
        assert results[0].category == "software"


class TestCategorySummaries:
    def test_summaries(self, tmp_db: Database) -> None:
        tmp_db.insert(100.0, "software", "", "2026-04-01")
        tmp_db.insert(200.0, "software", "", "2026-04-02")
        tmp_db.insert(500.0, "hosting", "", "2026-04-03")
        summaries = tmp_db.category_summaries()
        assert len(summaries) == 2
        # Sorted by total desc
        assert summaries[0].category == "hosting"
        assert summaries[0].total == 500.0
        assert summaries[1].category == "software"
        assert summaries[1].total == 300.0
        assert summaries[1].count == 2

    def test_summaries_with_date_filter(self, tmp_db: Database) -> None:
        tmp_db.insert(100.0, "a", "", "2026-01-15")
        tmp_db.insert(200.0, "b", "", "2026-06-15")
        summaries = tmp_db.category_summaries(start_date="2026-06-01", end_date="2026-06-30")
        assert len(summaries) == 1
        assert summaries[0].category == "b"

    def test_empty_summaries(self, tmp_db: Database) -> None:
        summaries = tmp_db.category_summaries()
        assert summaries == []
