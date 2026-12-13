import sqlite3

import pytest

from logline import db, report


@pytest.fixture()
def conn():
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    db.init_db(connection)
    return connection


def test_import_rejects_overlong_title(conn):
    with pytest.raises(ValueError, match="at most 500"):
        report.import_entries(conn, [{"title": "x" * 501}])
    assert db.list_entries(conn) == []


def test_import_rejects_bogus_created_at(conn):
    for bad in ("not-a-date", "2026-13-40T99:99:99+00:00"):
        with pytest.raises(ValueError, match="created_at"):
            report.import_entries(conn, [{"title": "ok", "created_at": bad}])
    assert db.list_entries(conn) == []


def test_import_accepts_exported_shape(conn):
    count = report.import_entries(
        conn,
        [{"title": "ok", "body": "b", "created_at": "2026-10-02T09:00:00+00:00",
          "mood": "", "tags": "a, b"}],
    )
    assert count == 1
    assert db.list_entries(conn)[0]["tags"] == "a,b"
