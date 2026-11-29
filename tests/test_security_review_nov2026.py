"""Regression tests for the November 2026 security review.

Each test asserts the safe behaviour and failed before the matching fix.
Finding numbers (F1..F9) refer to that review.

A note on multi-client tests: the ``db_session`` fixture holds one app
context open for the whole test, and Flask-Login caches the loaded user on
``flask.g``. Without ``_forget_cached_user()`` a second test client would
inherit the first client's identity (or its logged-out state) and the test
would pass or fail for the wrong reason.
"""

import logging

import pytest
from flask import g

PW = "Tester-1234"


def _forget_cached_user():
    g.pop("_login_user", None)


def _login(app, username, **kwargs):
    client = app.test_client()
    r = client.post("/login", data={"username": username, "password": PW}, **kwargs)
    assert r.status_code in (301, 302), r.status_code
    _forget_cached_user()
    return client


@pytest.fixture
def limiter_on():
    """Rate limiting is off in the shared fixtures; switch it on for one test."""
    import app as appmod
    appmod.limiter.enabled = True
    appmod.limiter.reset()
    yield
    appmod.limiter.reset()
    appmod.limiter.enabled = False


# ─────────────────────────────────────────────────────────────────────
# F1 — a copied session or remember-me cookie must be revocable
# ─────────────────────────────────────────────────────────────────────

class TestCopiedCookies:

    def _copies(self, app, user):
        owner = _login(app, user.username)
        return owner, {
            "remember_token": owner.get_cookie("remember_token").value,
            "session": owner.get_cookie("session").value,
        }

    def _replay(self, app, name, value, path="/api/v1/users"):
        _forget_cached_user()
        thief = app.test_client()
        thief.set_cookie(name, value)
        r = thief.get(path, follow_redirects=False)
        _forget_cached_user()
        return r.status_code

    def test_identity_carries_the_session_token(self, admin_user):
        assert admin_user.session_token
        assert admin_user.get_id() == f"{admin_user.id}:{admin_user.session_token}"

    def test_session_copy_works_while_live(self, app, admin_user):
        # Sanity check that the replay helper really authenticates.
        _, copies = self._copies(app, admin_user)
        assert self._replay(app, "session", copies["session"]) == 200

    def test_remember_cookie_alone_never_authenticates(self, app, admin_user):
        """It carries no timestamp, so it cannot satisfy the absolute timeout."""
        _, copies = self._copies(app, admin_user)
        assert self._replay(app, "remember_token", copies["remember_token"]) in (301, 302)

    @pytest.mark.parametrize("cookie", ["session", "remember_token"])
    def test_copies_die_on_logout(self, app, admin_user, cookie):
        owner, copies = self._copies(app, admin_user)
        owner.get("/logout")
        assert self._replay(app, cookie, copies[cookie]) in (301, 302)

    @pytest.mark.parametrize("change", [
        {"password": "Different-9876"}, {"role": "viewer"}, {"is_active": False},
    ])
    def test_copies_die_when_an_admin_changes_the_account(
            self, app, db_session, admin_user, manager_user, change):
        _, copies = self._copies(app, manager_user)
        admin = _login(app, admin_user.username)
        assert admin.patch(f"/api/v1/users/{manager_user.id}", json=change).status_code == 200
        assert self._replay(app, "session", copies["session"], "/account") in (301, 302)
        assert self._replay(app, "remember_token", copies["remember_token"], "/account") in (301, 302)

    def test_own_password_change_revokes_other_sessions_only(self, app, admin_user):
        _, copies = self._copies(app, admin_user)
        editor = _login(app, admin_user.username)
        r = editor.patch(f"/api/v1/users/{admin_user.id}", json={"password": "Different-9876"})
        assert r.status_code == 200
        _forget_cached_user()
        assert editor.get("/account", follow_redirects=False).status_code == 200
        assert self._replay(app, "session", copies["session"], "/account") in (301, 302)

    def test_legacy_bare_id_identity_is_rejected(self, app, admin_user):
        """Cookies issued before the token existed carry only the user id."""
        c = app.test_client()
        with c.session_transaction() as s:
            s["_user_id"] = str(admin_user.id)
        _forget_cached_user()
        assert c.get("/account", follow_redirects=False).status_code in (301, 302)

    def test_session_without_login_clock_is_expired(self, app, admin_user):
        c = _login(app, admin_user.username)
        with c.session_transaction() as s:
            s.pop("login_time")
        _forget_cached_user()
        assert c.get("/account", follow_redirects=False).status_code in (301, 302)

    def test_login_session_survives_browser_restart(self, app, admin_user):
        c = app.test_client()
        r = c.post("/login", data={"username": admin_user.username, "password": PW})
        session_cookie = [v for v in r.headers.get_all("Set-Cookie") if v.startswith("session=")]
        assert session_cookie and "Expires=" in session_cookie[0]


# ─────────────────────────────────────────────────────────────────────
# F2 — stored URLs must be plain http(s)
# ─────────────────────────────────────────────────────────────────────

BAD_URLS = ["javascript:alert(document.domain)", "data:text/html,<script>1</script>",
            "//evil.example/x", "https://user:pw@example.com/", "example.com"]


class TestStoredUrls:

    @pytest.mark.parametrize("url", BAD_URLS)
    def test_museum_website_rejected(self, manager_client, url):
        r = manager_client.post("/api/v1/museums", json={
            "name": "X Museum", "city": "Dayton", "country": "United States",
            "region": "North America", "website": url})
        assert r.status_code == 400

    @pytest.mark.parametrize("url", BAD_URLS)
    def test_fact_source_rejected(self, manager_client, url):
        r = manager_client.post("/api/v1/facts", json={"fact": "A fact.", "source_url": url})
        assert r.status_code == 400

    @pytest.mark.parametrize("field", ["source_url", "wikipedia_url"])
    @pytest.mark.parametrize("url", BAD_URLS)
    def test_type_urls_rejected(self, manager_client, field, url):
        r = manager_client.post("/api/v1/aircraft-types", json={
            "model": "ZZ-1", "display_name": "ZZ-1", "description": "d", field: url})
        assert r.status_code == 400

    def test_bulk_import_rejects_bad_website(self, admin_client):
        r = admin_client.post("/api/v1/museums/bulk_import", json={"format": "json", "data": (
            '[{"name":"B Museum","city":"Dayton","region":"North America",'
            '"website":"javascript:alert(1)"}]')})
        report = r.get_json()
        assert report["created"] == 0
        assert any(e["field"] == "website" for e in report["errors"])

    def test_good_urls_still_accepted(self, manager_client):
        r = manager_client.post("/api/v1/facts", json={
            "fact": "A fact.", "source_url": "https://example.com/a?b=1"})
        assert r.status_code == 201

    def test_legacy_website_does_not_block_other_edits(
            self, db_session, admin_client, make_museum):
        m = make_museum(website="www.legacy.example")
        r = admin_client.patch(f"/api/v1/museums/{m.id}", json={"city": "Elsewhere"})
        assert r.status_code == 200
        r = admin_client.patch(f"/api/v1/museums/{m.id}", json={"website": "www.still-bad.example"})
        assert r.status_code == 400


# ─────────────────────────────────────────────────────────────────────
# F3 — lockout must not be a way to block someone else's account
# ─────────────────────────────────────────────────────────────────────

class TestLockoutScope:

    def _fail(self, app, username, ip, times):
        c = app.test_client()
        for _ in range(times):
            c.post("/login", data={"username": username, "password": "wrong-0000"},
                   environ_base={"REMOTE_ADDR": ip})
        return c

    def test_stranger_cannot_lock_the_owner_out(self, app, db_session, admin_user):
        from config import Config
        self._fail(app, admin_user.username, "198.51.100.9", Config.LOGIN_LOCKOUT_MAX_ATTEMPTS + 2)
        _forget_cached_user()
        r = app.test_client().post(
            "/login", data={"username": admin_user.username, "password": PW},
            environ_base={"REMOTE_ADDR": "192.0.2.10"})
        assert r.status_code in (301, 302)

    def test_guessing_address_is_locked_even_with_right_password(self, app, db_session, admin_user):
        from config import Config
        c = self._fail(app, admin_user.username, "198.51.100.9", Config.LOGIN_LOCKOUT_MAX_ATTEMPTS)
        r = c.post("/login", data={"username": admin_user.username, "password": PW},
                   environ_base={"REMOTE_ADDR": "198.51.100.9"})
        assert r.status_code == 200

    def test_account_wide_backstop_still_exists(self, app, db_session, admin_user, monkeypatch):
        from config import Config
        monkeypatch.setattr(Config, "LOGIN_LOCKOUT_GLOBAL_MAX_ATTEMPTS", 6)
        for n in range(6):   # one guess from each of six addresses
            self._fail(app, admin_user.username, f"203.0.113.{n + 1}", 1)
        db_session.refresh(admin_user)
        assert admin_user.is_locked

    def test_success_clears_the_pair_counter(self, app, db_session, admin_user):
        import models
        self._fail(app, admin_user.username, "198.51.100.9", 2)
        app.test_client().post("/login", data={"username": admin_user.username, "password": PW},
                               environ_base={"REMOTE_ADDR": "198.51.100.9"})
        assert models.LoginThrottle.query.count() == 0

    def test_response_does_not_reveal_whether_account_exists(self, app, db_session, client, admin_user):
        from config import Config
        def last_page(username):
            page = ""
            for _ in range(Config.LOGIN_LOCKOUT_MAX_ATTEMPTS + 1):
                page = client.post("/login", data={"username": username, "password": "wrong-0000"}
                                   ).get_data(as_text=True)
            return page
        known, unknown = last_page(admin_user.username), last_page("no_such_user")
        assert ("too many failed" in known) == ("too many failed" in unknown)
        assert "temporarily locked" not in known

    def test_public_board_does_not_publish_roles(self, db_session, client, admin_user):
        admin_user.contribution_count = 3
        db_session.commit()
        rows = client.get("/api/v1/contributors").get_json()
        assert rows and all("role" not in row for row in rows)


# ─────────────────────────────────────────────────────────────────────
# F4 — anonymous geocoding is bounded
# ─────────────────────────────────────────────────────────────────────

class TestGeocodingBounds:

    @pytest.fixture
    def fake_geocoder(self, monkeypatch):
        import geocoder
        calls = []
        monkeypatch.setattr(geocoder, "_geopy_lookup",
                            lambda q: (calls.append(q), (None, None))[1])
        monkeypatch.setattr(geocoder, "_pgeocode_lookup", lambda *a, **k: (None, None))
        geocoder._reset_miss_cache()
        yield calls
        geocoder._reset_miss_cache()

    @pytest.mark.parametrize("path", [
        "/api/v1/museums/nearest?location={}", "/api/v1/museums/nearby?location={}",
        "/api/v1/nearest?aircraft=x&location={}", "/api/nearest?aircraft=x&location={}",
        "/api/museums/nearby?location={}",
    ])
    def test_burst_is_rate_limited(self, client, fake_geocoder, limiter_on, path):
        codes = [client.get(path.format(f"nowhere-town-{i}")).status_code for i in range(60)]
        assert 429 in codes
        assert len(fake_geocoder) < 60

    def test_repeat_of_an_unresolvable_string_does_not_call_out_again(self, client, fake_geocoder):
        for _ in range(5):
            client.get("/api/v1/museums/nearest?location=nowhere-town-zzzz")
        assert len(fake_geocoder) == 1

    def test_overlong_location_never_reaches_the_geocoder(self, client, fake_geocoder):
        r = client.get("/api/v1/museums/nearest?location=" + "a" * 500)
        assert r.status_code == 404
        assert fake_geocoder == []


# ─────────────────────────────────────────────────────────────────────
# F5 — audit trail integrity
# ─────────────────────────────────────────────────────────────────────

class _Grab(logging.Handler):
    def __init__(self):
        super().__init__()
        self.lines = []

    def emit(self, record):
        self.lines.append(record.getMessage())


@pytest.fixture
def grab_log():
    import logger
    attached = []

    def _attach(log):
        handler = _Grab()
        log.addHandler(handler)
        attached.append((log, handler))
        return handler

    yield _attach
    for log, handler in attached:
        log.removeHandler(handler)


class TestAuditTrail:

    def test_login_ip_ignores_client_supplied_header(self, app, db_session, admin_user):
        # A visitor reaching gunicorn directly (non-loopback peer) cannot
        # choose its recorded address. Behind the local nginx, the proxy's
        # header is trusted instead: see test_login_behind_proxy.py.
        app.test_client().post(
            "/login", data={"username": admin_user.username, "password": PW},
            headers={"X-Forwarded-For": "203.0.113.77"},
            environ_base={"REMOTE_ADDR": "198.51.100.5"})
        db_session.refresh(admin_user)
        assert admin_user.last_login_ip == "198.51.100.5"

    def test_username_cannot_forge_an_auth_log_line(self, client, db_session, grab_log):
        import logger
        handler = grab_log(logger.auth_log)
        client.post("/login", data={
            "username": "x\nLOGIN_SUCCESS user=admin ip=10.0.0.1", "password": "nope-1234"})
        assert handler.lines and all("\n" not in line for line in handler.lines)

    def test_path_cannot_forge_an_access_log_line(self, client, db_session, grab_log):
        import logger
        handler = grab_log(logger.access_log)
        client.get("/nope%0a127.0.0.1 admin GET /admin/users")
        assert handler.lines and all("\n" not in line and "\r" not in line for line in handler.lines)


# ─────────────────────────────────────────────────────────────────────
# F6 — hidden content stays hidden from non-staff
# ─────────────────────────────────────────────────────────────────────

class TestHiddenContent:

    @pytest.fixture
    def draft_type(self, db_session):
        import models
        t = models.AircraftType(model="QQ-9", display_name="QQ-9 DRAFT", description="draft",
                                match_key="qq9", slug="qq-9", manufacturer_scope="",
                                is_published=False)
        db_session.add(t)
        db_session.commit()
        return t

    def test_viewer_cannot_see_hidden_facts(self, db_session, viewer_client):
        import models
        db_session.add(models.AircraftFact(fact="DISPUTED-HIDDEN", is_active=False))
        db_session.commit()
        body = viewer_client.get("/api/v1/facts?include_inactive=1").get_data(as_text=True)
        assert "DISPUTED-HIDDEN" not in body

    def test_viewer_cannot_see_draft_types(self, viewer_client, draft_type):
        assert "QQ-9 DRAFT" not in viewer_client.get("/api/v1/aircraft-types").get_data(as_text=True)
        assert viewer_client.get(f"/api/v1/aircraft-types/{draft_type.id}").status_code == 404

    def test_manager_still_sees_draft_types(self, manager_client, draft_type):
        assert "QQ-9 DRAFT" in manager_client.get("/api/v1/aircraft-types").get_data(as_text=True)

    def test_manager_api_key_sees_draft_types(self, app, db_session, manager_user, draft_type):
        import models
        key, raw = models.ApiKey.generate(manager_user.id, permissions="read")
        db_session.add(key)
        db_session.commit()
        r = app.test_client().get("/api/v1/aircraft-types",
                                  headers={"Authorization": f"Bearer {raw}"})
        assert "QQ-9 DRAFT" in r.get_data(as_text=True)


# ─────────────────────────────────────────────────────────────────────
# F7 — both key-creation routes share one set of limits
# ─────────────────────────────────────────────────────────────────────

class TestKeyCreation:

    def test_per_user_route_is_rate_limited(self, app, viewer_user, limiter_on):
        c = _login(app, viewer_user.username)
        codes = [c.post(f"/api/v1/users/{viewer_user.id}/keys", json={"label": f"k{i}"}).status_code
                 for i in range(15)]
        assert 429 in codes

    def test_per_user_route_honours_expiry(self, viewer_client, viewer_user):
        r = viewer_client.post(f"/api/v1/users/{viewer_user.id}/keys", json={"expires_in_days": 7})
        assert r.status_code == 201
        keys = viewer_client.get("/api/v1/keys").get_json()
        assert keys[0]["expires_at"] is not None

    @pytest.mark.parametrize("route", ["/api/v1/keys", "/api/v1/users/{id}/keys"])
    def test_active_key_cap(self, viewer_client, viewer_user, monkeypatch, route):
        from config import Config
        monkeypatch.setattr(Config, "API_KEY_MAX_ACTIVE", 2)
        url = route.format(id=viewer_user.id)
        assert [viewer_client.post(url, json={}).status_code for _ in range(3)] == [201, 201, 400]

    @pytest.mark.parametrize("body", [{"label": {"a": 1}}, {"label": "x" * 101},
                                      {"expires_in_days": True}, {"expires_in_days": 0}])
    def test_bad_key_options_are_client_errors(self, viewer_client, viewer_user, body):
        assert viewer_client.post("/api/v1/keys", json=body).status_code == 400
        assert viewer_client.post(f"/api/v1/users/{viewer_user.id}/keys", json=body).status_code == 400


# ─────────────────────────────────────────────────────────────────────
# F8 — the site always keeps one active admin
# ─────────────────────────────────────────────────────────────────────

class TestLastAdmin:

    @pytest.mark.parametrize("change", [{"role": "viewer"}, {"is_active": False}])
    def test_sole_admin_cannot_remove_own_admin(self, admin_client, admin_user, change):
        assert admin_client.patch(f"/api/v1/users/{admin_user.id}", json=change).status_code == 409

    def test_with_a_second_admin_the_change_is_allowed(self, db_session, admin_client, admin_user):
        import models
        other = models.User(username="admin_two", role="admin")
        other.set_password(PW)
        db_session.add(other)
        db_session.commit()
        assert admin_client.patch(f"/api/v1/users/{other.id}", json={"role": "viewer"}).status_code == 200
        # ...and now admin_test is the last one again.
        assert admin_client.patch(f"/api/v1/users/{admin_user.id}", json={"role": "viewer"}).status_code == 409

    def test_disabled_admin_does_not_count(self, db_session, admin_client, admin_user):
        import models
        other = models.User(username="admin_off", role="admin", is_active_user=False)
        other.set_password(PW)
        db_session.add(other)
        db_session.commit()
        assert admin_client.patch(f"/api/v1/users/{admin_user.id}", json={"role": "manager"}).status_code == 409


# ─────────────────────────────────────────────────────────────────────
# F9 — wrong JSON types are 400s, never 500s
# ─────────────────────────────────────────────────────────────────────

@pytest.fixture
def no_propagate(app):
    old = app.config.get("PROPAGATE_EXCEPTIONS")
    app.config["PROPAGATE_EXCEPTIONS"] = False
    yield
    app.config["PROPAGATE_EXCEPTIONS"] = old


@pytest.mark.parametrize("path,body", [
    ("/api/v1/templates", {"name": {"a": 1}, "manufacturer": "M", "model": "X"}),
    ("/api/v1/templates", {"name": "T1", "manufacturer": "M", "model": "X", "aliases": [1, 2]}),
    ("/api/v1/templates", {"name": "T1", "manufacturer": "M", "model": "X", "aliases": "A;B"}),
    ("/api/v1/facts", {"fact": "ok", "source_url": 5}),
    ("/api/v1/facts", {"fact": 5}),
    ("/api/v1/aircraft-types", {"model": 5, "display_name": "d", "description": "d"}),
    ("/api/v1/aircraft-types", {"model": "M", "display_name": "d", "description": "d",
                                "engines": {"x": 1}}),
])
def test_wrong_types_are_client_errors(manager_client, no_propagate, path, body):
    assert manager_client.post(path, json=body).status_code == 400


def test_wrong_exhibit_notes_type(db_session, manager_client, manager_user, no_propagate,
                                  make_aircraft, make_museum):
    import models
    a, m = make_aircraft(), make_museum()
    db_session.add(models.UserMuseumAssignment(user_id=manager_user.id, museum_id=m.id))
    db_session.commit()
    r = manager_client.post("/api/v1/exhibits",
                            json={"aircraft_id": a.id, "museum_id": m.id, "notes": {"x": 1}})
    assert r.status_code == 400


@pytest.mark.parametrize("body", [
    {"username": "u1", "password": PW, "assigned_countries": [1]},
    {"username": "u1", "password": PW, "assigned_museums": ["x"]},
    {"username": "u1", "password": PW, "email": 5},
    {"username": 5, "password": PW},
])
def test_wrong_user_payload_types(admin_client, no_propagate, body):
    assert admin_client.post("/api/v1/users", json=body).status_code == 400


# ─────────────────────────────────────────────────────────────────────
# Hardening — post-login redirect target
# ─────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("target", ["/\\evil.example", "/\\/evil.example", "\\\\evil.example",
                                    "/ok\nSet-Cookie: x=1", " /admin", "//evil.example"])
def test_next_with_backslash_or_control_chars_is_dropped(app, admin_user, target):
    r = app.test_client().post("/login", query_string={"next": target},
                               data={"username": admin_user.username, "password": PW})
    assert r.headers["Location"] == "/admin"
