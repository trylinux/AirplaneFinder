"""Admin lockout behind nginx (Nov 2026).

Production runs gunicorn on 127.0.0.1 behind nginx. The login hardening
keyed its per-address lock and the login rate limits on request.remote_addr,
which behind the proxy is 127.0.0.1 for every visitor, so a bot guessing at
a username locked that user out for everyone. And the account-wide counter
only reset on a successful login, so once past the threshold every later
failure relocked immediately: a permanent lockout under steady bot traffic.
"""

import os
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(__file__))
from conftest import _make_user, _TEST_PW  # noqa: E402

import pytest


def _env(peer, xff=None, real_ip=None):
    env = {"REMOTE_ADDR": peer}
    if xff is not None:
        env["HTTP_X_FORWARDED_FOR"] = xff
    if real_ip is not None:
        env["HTTP_X_REAL_IP"] = real_ip
    return env


def _post_login(client, username, password, **env):
    return client.post("/login", data={"username": username, "password": password},
                       environ_base=_env(**env))


# ── _LocalProxyFix ───────────────────────────────────────────────────

@pytest.mark.parametrize("peer,xff,real_ip,expected", [
    ("127.0.0.1", "203.0.113.7", None, "203.0.113.7"),
    ("::1", "203.0.113.7", None, "203.0.113.7"),
    # Client-prepended entries are ignored: nginx appends the real one last.
    ("127.0.0.1", "6.6.6.6, 203.0.113.7", None, "203.0.113.7"),
    ("127.0.0.1", None, "198.51.100.4", "198.51.100.4"),
    # A non-loopback peer is the visitor itself: its headers are not trusted.
    ("203.0.113.9", "6.6.6.6", "6.6.6.6", "203.0.113.9"),
    # Garbage in the header leaves the peer address alone.
    ("127.0.0.1", "not-an-ip", None, "127.0.0.1"),
    ("127.0.0.1", None, None, "127.0.0.1"),
])
def test_local_proxy_fix_resolves_client(peer, xff, real_ip, expected):
    from app import _LocalProxyFix
    seen = {}

    def inner(environ, start_response):
        seen["addr"] = environ["REMOTE_ADDR"]
        return []

    _LocalProxyFix(inner)(_env(peer, xff, real_ip), lambda *a: None)
    assert seen["addr"] == expected


def test_proxy_fix_is_installed(app):
    from app import _LocalProxyFix
    assert isinstance(app.wsgi_app, _LocalProxyFix)


# ── The outage itself ────────────────────────────────────────────────

def test_bot_behind_proxy_cannot_lock_out_owner(app, client, db_session):
    _make_user(db_session, "zach", "admin")
    for _ in range(10):
        _post_login(client, "zach", "wrong-guess", peer="127.0.0.1", xff="203.0.113.66")
    r = _post_login(client, "zach", _TEST_PW, peer="127.0.0.1", xff="198.51.100.10")
    assert r.status_code == 302, r.data[:300]
    assert r.headers["Location"].endswith("/admin")


def test_throttle_is_keyed_on_real_client(app, client, db_session):
    import models
    _make_user(db_session, "zach", "admin")
    _post_login(client, "zach", "nope", peer="127.0.0.1", xff="203.0.113.66")
    rows = models.LoginThrottle.query.all()
    assert [(r.username, r.ip) for r in rows] == [("zach", "203.0.113.66")]


# ── Account-wide counter decays once a lock expires ──────────────────

def test_expired_account_lock_resets_counter(db_session):
    import models
    u = _make_user(db_session, "zach", "admin")
    u.failed_login_count = 500
    u.locked_until = datetime.now(timezone.utc) - timedelta(seconds=1)
    db_session.commit()
    assert u.register_failed_login(50, 900) is False
    assert u.failed_login_count == 1
    assert not u.is_locked


def test_owner_can_log_in_after_lock_expires_despite_history(app, client, db_session):
    u = _make_user(db_session, "zach", "admin")
    u.failed_login_count = 500
    u.locked_until = datetime.now(timezone.utc) - timedelta(seconds=1)
    db_session.commit()
    # A stray bot failure after expiry must not relock immediately.
    _post_login(client, "zach", "bot", peer="127.0.0.1", xff="203.0.113.66")
    r = _post_login(client, "zach", _TEST_PW, peer="127.0.0.1", xff="198.51.100.10")
    assert r.status_code == 302, r.data[:300]
