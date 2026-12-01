"""Rules from the Nov 2026 security review, applied to code main gained after it.

The review (docs/code-review-2026-11-04.md) predates Learn, the sources
registry and the types-batch work. These pin its rules on that code.
"""
import pytest


# ── client address behind a proxy ──

@pytest.mark.parametrize("hops, expected", [
    (0, "127.0.0.1"),      # default: the proxy's own address, header ignored
    (1, "203.0.113.9"),    # one trusted proxy: the address it appended
])
def test_proxy_fix_setting_controls_client_address(hops, expected):
    """What the wrapper does to the address every limit keys on."""
    from flask import Flask
    from werkzeug.middleware.proxy_fix import ProxyFix
    app = Flask(__name__)

    @app.route("/_addr")
    def _addr():
        from flask import request
        return request.remote_addr or ""

    # Same wiring as create_app(): wrap only when the setting is positive.
    if hops > 0:
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=hops, x_proto=hops)
    r = app.test_client().get("/_addr", headers={"X-Forwarded-For": "203.0.113.9"},
                              environ_base={"REMOTE_ADDR": "127.0.0.1"})
    assert r.get_data(as_text=True) == expected


def test_proxy_fix_defaults_off():
    """Turning it on is a deployment decision: with nothing in front adding
    X-Forwarded-For, a client could choose its own address."""
    import config
    assert config.Config.PROXY_FIX_X_FOR == 0


def test_create_app_wraps_wsgi_only_when_configured(monkeypatch):
    import app as appmod
    import config
    from werkzeug.middleware.proxy_fix import ProxyFix
    built = {}
    real_flask = appmod.Flask

    def fake_flask(*a, **kw):
        built["app"] = real_flask("proxy_test", **{k: v for k, v in kw.items()
                                                    if k == "static_url_path"})
        return built["app"]

    monkeypatch.setattr(appmod, "Flask", fake_flask)
    monkeypatch.setattr(appmod.db, "init_app", lambda app: None)
    monkeypatch.setattr(appmod.csrf, "init_app", lambda app: None)
    monkeypatch.setattr(appmod.limiter, "init_app", lambda app: None)
    monkeypatch.setattr(config.Config, "SECRET_KEY", "test-secret-key-not-for-production")
    for hops, wrapped in ((0, False), (1, True)):
        monkeypatch.setattr(config.Config, "PROXY_FIX_X_FOR", hops)
        try:
            appmod.create_app()
        except Exception:
            pass   # later init steps need the real app; the wrapper is set first
        assert isinstance(built["app"].wsgi_app, ProxyFix) is wrapped


# ── drafts and API-key permission ──

@pytest.fixture
def draft_type(db_session):
    from models import AircraftType
    t = AircraftType(model="Draft", match_key="DRAFT", slug="draft", display_name="Draft",
                     description="Draft", is_published=False)
    db_session.add(t)
    db_session.commit()
    return t


def _key(db_session, user, permissions):
    from models import ApiKey
    key, raw = ApiKey.generate(user.id, permissions=permissions)
    db_session.add(key)
    db_session.commit()
    return raw


def test_staff_key_reads_drafts_and_a_bad_key_does_not(client, db_session, admin_user,
                                                        draft_type):
    """A staff account's key reads drafts at any permission (a draft read is
    a read); an invalid key never falls back to a session and sees nothing."""
    from models import TypeHistory
    db_session.add(TypeHistory(aircraft_type_id=draft_type.id, summary="Secret draft.",
                               status="draft"))
    db_session.commit()
    fresh = client.application.test_client()
    raw = _key(db_session, admin_user, "read")
    assert fresh.get("/api/v1/learn/draft",
                     headers={"Authorization": "Bearer " + raw}).status_code == 200
    assert fresh.get("/api/v1/learn/draft",
                     headers={"Authorization": "Bearer nope"}).status_code == 404


# ── one URL rule everywhere ──

@pytest.mark.parametrize("url", [
    "https://example.com/a b",            # embedded space
    "https://example.com/\x01",           # control character
    "https:\\\\example.com\\x",           # backslashes
    "https://example.com:99999/",         # malformed port
    "javascript:alert(1)",
    "https://user:pw@example.com/",
])
def test_legacy_url_validator_uses_the_review_rule(url):
    from validators import http_url_error
    assert http_url_error(url) is not None


def test_legacy_url_validator_still_accepts_plain_links():
    from validators import http_url_error
    assert http_url_error("https://en.wikipedia.org/wiki/Boeing_B-29_Superfortress") is None
    assert http_url_error("") is None and http_url_error(None) is None


def test_citation_url_with_control_character_is_rejected(admin_client, db_session):
    from models import Source
    db_session.add(Source(slug="nmusaf", name="NMUSAF", kind="official"))
    db_session.commit()
    import citations as cite
    rows, errors = cite.validate_citations(
        [{"source": "nmusaf", "url": "https://example.org/\x0bpage"}], cite.SourceResolver())
    assert errors


def test_learn_wikipedia_link_ignores_unsafe_urls():
    from types import SimpleNamespace as NS
    from learn import wikipedia_link
    for bad in ("javascript:alert(1)", "https://user:pw@en.wikipedia.org/wiki/X",
                "https://en.wikipedia.org/wiki/X\x00"):
        assert wikipedia_link(NS(wikipedia_url=bad), []) is None
    assert wikipedia_link(NS(wikipedia_url="https://en.wikipedia.org/wiki/Avro_Vulcan"), []) \
        == ("https://en.wikipedia.org/wiki/Avro_Vulcan", "Avro Vulcan")


# ── responses ──

def test_private_response_keeps_a_stricter_handler_header(client, db_session, admin_user,
                                                          draft_type):
    raw = _key(db_session, admin_user, "readwrite")
    r = client.application.test_client().get(
        "/api/v1/aircraft-types", headers={"Authorization": "Bearer " + raw})
    assert r.cache_control.no_store and r.cache_control.private


def test_invalid_fields_error_names_the_field(admin_client):
    r = admin_client.post("/api/v1/aircraft-types", json={
        "model": "ZZ-1", "display_name": "x", "description": "x", "wing_type": "sesquiplane"})
    assert r.status_code == 400
    body = r.get_json()
    assert "wing_type" in body["error"] and body["errors"][0]["field"] == "wing_type"


def test_fact_designations_list_passes_shared_validation(admin_client, db_session):
    r = admin_client.post("/api/v1/facts", json={"fact": "x", "designations": ["B-52", "B-1"]})
    assert r.status_code == 201 and r.get_json()["designations"] == ["B-52", "B-1"]
    r = admin_client.post("/api/v1/facts", json={"fact": "x", "designations": {"a": 1}})
    assert r.status_code == 400
