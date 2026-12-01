"""The users-row contention that turned concurrent API writes into 500s.

MariaDB 11.6+ (innodb_snapshot_isolation=ON) fails a REPEATABLE READ
transaction with error 1020 when it updates a row another transaction
changed since it was read. Every API write read the caller's users row and
then rewrote contribution_count on it. Two defences, both pinned here: the
counter is one atomic UPDATE, and MySQL/MariaDB connections use READ
COMMITTED.
"""
import importlib

from models import User


def test_increment_is_atomic_and_counts(admin_client, admin_user, db_session, make_aircraft):
    before = db_session.get(User, admin_user.id).contribution_count or 0
    a = make_aircraft(tail_number="77-0001")
    for i in range(3):
        r = admin_client.patch(f"/api/v1/aircraft/{a.id}", json={"description": f"Text {i}."})
        assert r.status_code == 200
    db_session.expire_all()
    assert db_session.get(User, admin_user.id).contribution_count == before + 3


def test_mariadb_engine_uses_read_committed():
    from config import isolation_options
    assert isolation_options("mysql+pymysql://u:p@h:3306/db") == {"isolation_level": "READ COMMITTED"}
    assert isolation_options("mariadb+pymysql://u:p@h/db") == {"isolation_level": "READ COMMITTED"}


def test_sqlite_engine_has_no_isolation_override():
    from config import isolation_options
    assert isolation_options("sqlite:///:memory:") == {}
