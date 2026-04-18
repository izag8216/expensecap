"""Shared test fixtures for expensecap."""

from __future__ import annotations

from pathlib import Path

import pytest

from expensecap.database import Database


@pytest.fixture
def tmp_db(tmp_path: Path) -> Database:
    """Provide a temporary database that cleans up after the test."""
    db = Database(tmp_path / "test.db")
    db.initialize()
    yield db
    db.close()
