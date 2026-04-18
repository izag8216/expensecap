"""SQLite database operations for expensecap."""

from __future__ import annotations

import os
import sqlite3
from datetime import date
from pathlib import Path

from .models import CategorySummary, Expense

DEFAULT_DB_DIR = Path.home() / ".expensecap"
DEFAULT_DB_PATH = DEFAULT_DB_DIR / "expenses.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL NOT NULL CHECK(amount > 0),
    category TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    date TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


class Database:
    """Manages the expensecap SQLite database."""

    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or DEFAULT_DB_PATH
        self._conn: sqlite3.Connection | None = None

    @property
    def conn(self) -> sqlite3.Connection:
        if self._conn is None:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self._conn = sqlite3.connect(str(self.db_path))
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA foreign_keys=ON")
        return self._conn

    def initialize(self) -> bool:
        """Create database schema. Returns True if created, False if already exists."""
        if self.db_path.exists():
            return False
        self.conn.executescript(SCHEMA)
        self.conn.commit()
        os.chmod(str(self.db_path), 0o600)
        return True

    def ensure_initialized(self) -> None:
        """Ensure database is initialized, creating if needed."""
        if not self.db_path.exists():
            self.initialize()

    def insert(self, amount: float, category: str, note: str, date_str: str) -> int:
        """Insert an expense entry. Returns the new entry ID."""
        created_at = date.today().isoformat()
        cursor = self.conn.execute(
            "INSERT INTO expenses "
            "(amount, category, note, date, created_at) VALUES (?, ?, ?, ?, ?)",
            (amount, category.lower().strip(), note, date_str, created_at),
        )
        self.conn.commit()
        return cursor.lastrowid  # type: ignore[return-value]

    def get_by_id(self, entry_id: int) -> Expense | None:
        """Get a single expense by ID."""
        row = self.conn.execute(
            "SELECT * FROM expenses WHERE id = ?", (entry_id,)
        ).fetchone()
        if row is None:
            return None
        return Expense(
            id=row["id"],
            amount=row["amount"],
            category=row["category"],
            note=row["note"],
            date=row["date"],
            created_at=row["created_at"],
        )

    def update(self, entry_id: int, **fields: object) -> Expense | None:
        """Update specified fields of an expense. Returns updated entry or None."""
        current = self.get_by_id(entry_id)
        if current is None:
            return None
        allowed = {"amount", "category", "note", "date"}
        updates = {k: v for k, v in fields.items() if k in allowed and v is not None}
        if not updates:
            return current
        if "category" in updates:
            updates["category"] = str(updates["category"]).lower().strip()
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        values = list(updates.values()) + [entry_id]
        self.conn.execute(f"UPDATE expenses SET {set_clause} WHERE id = ?", values)
        self.conn.commit()
        return self.get_by_id(entry_id)

    def delete(self, entry_id: int) -> Expense | None:
        """Delete an expense by ID. Returns the deleted entry or None."""
        entry = self.get_by_id(entry_id)
        if entry is None:
            return None
        self.conn.execute("DELETE FROM expenses WHERE id = ?", (entry_id,))
        self.conn.commit()
        return entry

    def query(
        self,
        start_date: str | None = None,
        end_date: str | None = None,
        category: str | None = None,
    ) -> list[Expense]:
        """Query expenses with optional filters."""
        conditions: list[str] = []
        params: list[object] = []
        if start_date:
            conditions.append("date >= ?")
            params.append(start_date)
        if end_date:
            conditions.append("date <= ?")
            params.append(end_date)
        if category:
            conditions.append("category = ?")
            params.append(category.lower().strip())
        where = " AND ".join(conditions) if conditions else "1=1"
        rows = self.conn.execute(
            f"SELECT * FROM expenses WHERE {where} ORDER BY date DESC, id DESC",
            params,
        ).fetchall()
        return [
            Expense(
                id=row["id"],
                amount=row["amount"],
                category=row["category"],
                note=row["note"],
                date=row["date"],
                created_at=row["created_at"],
            )
            for row in rows
        ]

    def category_summaries(
        self,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> list[CategorySummary]:
        """Get category summaries with counts and totals."""
        conditions: list[str] = []
        params: list[object] = []
        if start_date:
            conditions.append("date >= ?")
            params.append(start_date)
        if end_date:
            conditions.append("date <= ?")
            params.append(end_date)
        where = " AND ".join(conditions) if conditions else "1=1"
        rows = self.conn.execute(
            f"""
            SELECT category, COUNT(*) as count, SUM(amount) as total
            FROM expenses WHERE {where}
            GROUP BY category ORDER BY total DESC
            """,
            params,
        ).fetchall()
        return [
            CategorySummary(category=row["category"], count=row["count"], total=row["total"])
            for row in rows
        ]

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None
