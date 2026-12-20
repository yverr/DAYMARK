import sqlite3

import pytest

from database.connection import SCHEMA_VERSION, connect, initialize


@pytest.fixture
def conn():
    connection = connect(":memory:")
    initialize(connection)
    yield connection
    connection.close()


def test_initialize_creates_tasks_table(conn):
    tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()

    assert "tasks" in [row["name"] for row in tables]


def test_initialize_sets_schema_version(conn):
    version = conn.execute("PRAGMA user_version").fetchone()[0]

    assert version == SCHEMA_VERSION


def test_initialize_can_run_twice(conn):
    initialize(conn)  # should do nothing, not crash


def test_foreign_keys_are_enabled(conn):
    assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_invalid_priority_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO tasks (title, priority, created_at) "
            "VALUES ('x', 99, '2026-01-01T00:00:00')"
        )