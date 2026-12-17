import sqlite3

import pytest

from logline import db, report


@pytest.fixture()
def conn():
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    db.init_db(connection)
    return connection


def test_imported_old_entry_does_not_list_as_newest(conn):
    db.create_entry(conn, "newer", created_at="2026-12-01T09:00:00+00:00")
    report.import_entries(
        conn, [{"title": "old", "created_at": "2020-01-01T09:00:00+00:00"}]
    )
    assert [row["title"] for row in db.list_entries(conn)] == ["newer", "old"]
    assert [row["title"] for row in db.list_entries(conn, limit=1)] == ["newer"]
