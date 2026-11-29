"""Facts link into the catalogue by designation.

Every live fact was type-level trivia with aircraft_id NULL, so none of
them linked anywhere. A fact now names the designations it is about and
reaches every airframe of those types: on /facts, on each airframe's
page, and through an exact ?designation= filter on the aircraft list.
"""
import pytest

from models import split_designations


@pytest.fixture
def make_type(db_session):
    import models

    def _factory(**kwargs):
        defaults = dict(model="F-4", variant=None, display_name="McDonnell Douglas F-4 Phantom II",
                        description="x", manufacturer="McDonnell Douglas",
                        aircraft_type="fixed_wing", military_civilian="military",
                        manufacturer_scope="", slug="f-4", is_published=True)
        defaults.update(kwargs)
        t = models.AircraftType(**defaults)
        t.sync_key()
        db_session.add(t)
        db_session.commit()
        return t
    return _factory


@pytest.fixture
def make_fact(db_session):
    import models

    def _factory(**kwargs):
        f = models.AircraftFact(**{"fact": "A fact.", **kwargs})
        db_session.add(f)
        db_session.commit()
        return f
    return _factory


# ── parsing ──

def test_split_designations_cleans_and_dedupes():
    assert split_designations(" Harrier, AV-8 ;Sea  Harrier,, ") == ["Harrier", "AV-8", "Sea Harrier"]
    # same match key -> first spelling wins
    assert split_designations("SR-71, sr71, SR 71") == ["SR-71"]
    assert split_designations(None) == []
    assert split_designations(" , ; ") == []


# ── API link ──

def test_fact_without_type_page_links_to_exact_designation_list(client, make_aircraft, make_fact):
    make_aircraft(model="SR-71", variant="A", tail_number="61-7960")
    make_aircraft(model="SR-71", variant="B", tail_number="61-7956")
    make_fact(designations="SR-71")
    f = client.get("/api/v1/facts").get_json()["results"][0]
    assert f["designations"] == ["SR-71"]
    assert f["link"]["kind"] == "airframes"
    assert f["link"]["airframe_count"] == 2
    assert f["link"]["url"] == "/aircraft?designation=SR-71"


def test_fact_with_published_type_links_to_type_page(client, make_aircraft, make_type, make_fact):
    make_type()
    make_aircraft(model="F-4", variant="C", tail_number="64-0829")
    make_fact(designations="F-4")
    link = client.get("/api/v1/facts/random").get_json()["link"]
    assert link == {"kind": "type", "url": "/types/f-4",
                    "label": "McDonnell Douglas F-4 Phantom II", "airframe_count": 1,
                    "learn_url": None}       # no published history yet


def test_unpublished_type_is_not_linked(client, make_aircraft, make_type, make_fact):
    make_type(is_published=False)
    make_aircraft(model="F-4", variant="C", tail_number="64-0829")
    make_fact(designations="F-4")
    assert client.get("/api/v1/facts/random").get_json()["link"]["kind"] == "airframes"


def test_designation_matching_nothing_gives_null_link(client, make_fact):
    make_fact(designations="An-225")
    assert client.get("/api/v1/facts/random").get_json()["link"] is None


def test_designation_does_not_substring_match(client, make_aircraft, make_fact):
    """The free-text search turns "U-2" into every Po-2 and MU-2."""
    make_aircraft(manufacturer="Polikarpov", model="Po-2", tail_number="1")
    make_aircraft(manufacturer="Mitsubishi", model="MU-2", tail_number="2")
    make_aircraft(manufacturer="Lockheed", model="U-2", variant="C", tail_number="56-6680")
    make_fact(designations="U-2")
    assert client.get("/api/v1/facts/random").get_json()["link"]["airframe_count"] == 1


# ── aircraft list filter ──

def test_search_designation_filter_is_exact(client, make_aircraft):
    make_aircraft(manufacturer="Polikarpov", model="Po-2", tail_number="1")
    u2 = make_aircraft(manufacturer="Lockheed", model="U-2", variant="C", tail_number="56-6680")
    d = client.get("/api/v1/aircraft/search?designation=U-2").get_json()
    assert [a["id"] for a in d["results"]] == [u2.id]
    # still combinable with q
    assert client.get("/api/v1/aircraft/search?designation=U-2&q=nomatch").get_json()["total"] == 0


def test_search_designation_filter_takes_several(client, make_aircraft):
    make_aircraft(manufacturer="Hawker Siddeley", model="Harrier", variant="GR.3", tail_number="XZ133")
    make_aircraft(manufacturer="McDonnell Douglas", model="AV-8", variant="B", tail_number="162068")
    make_aircraft(manufacturer="Cessna", model="172", tail_number="N1")
    assert client.get("/api/aircraft/search?designation=Harrier, AV-8").get_json()["total"] == 2


def test_search_designation_with_no_match_returns_nothing(client, make_aircraft):
    make_aircraft(model="C-130", tail_number="1")
    assert client.get("/api/v1/aircraft/search?designation=An-225").get_json()["total"] == 0


# ── write path ──

def test_create_with_designations_string_or_list(admin_client, db_session):
    r = admin_client.post("/api/v1/facts", json={"fact": "x", "designations": "Harrier ,AV-8"})
    assert r.status_code == 201 and r.get_json()["designations"] == ["Harrier", "AV-8"]
    r = admin_client.post("/api/v1/facts", json={"fact": "y", "designations": ["B-52", "b52"]})
    assert r.get_json()["designations"] == ["B-52"]


def test_patch_sets_and_clears_designations(admin_client, db_session):
    fid = admin_client.post("/api/v1/facts", json={"fact": "x"}).get_json()["id"]
    r = admin_client.patch(f"/api/v1/facts/{fid}", json={"designations": "SR-71"})
    assert r.get_json()["designations"] == ["SR-71"]
    # untouched by an unrelated PATCH
    r = admin_client.patch(f"/api/v1/facts/{fid}", json={"is_active": True})
    assert r.get_json()["designations"] == ["SR-71"]
    r = admin_client.patch(f"/api/v1/facts/{fid}", json={"designations": ""})
    assert r.get_json()["designations"] == []


@pytest.mark.parametrize("bad", [42, {"a": 1}, ["ok", 3], "X" * 51])
def test_bad_designations_rejected(admin_client, db_session, bad):
    r = admin_client.post("/api/v1/facts", json={"fact": "x", "designations": bad})
    assert r.status_code == 400


# ── airframe page ──

def test_designation_fact_shows_on_every_matching_airframe(client, make_aircraft, make_fact):
    a = make_aircraft(model="SR-71", variant="A", tail_number="61-7960")
    other = make_aircraft(model="C-130", tail_number="55-0014")
    make_fact(fact="Leaked fuel on the ground.", designations="SR-71")
    assert b"Leaked fuel on the ground." in client.get(f"/aircraft/{a.id}").data
    assert b"Leaked fuel on the ground." not in client.get(f"/aircraft/{other.id}").data


def test_variant_level_fact_reaches_only_that_variant(client, make_aircraft, make_fact):
    a = make_aircraft(model="SR-71", variant="B", tail_number="61-7956")
    c = make_aircraft(model="SR-71", variant="A", tail_number="61-7960")
    make_fact(fact="Only two trainers built.", designations="SR-71B")
    assert b"Only two trainers built." in client.get(f"/aircraft/{a.id}").data
    assert b"Only two trainers built." not in client.get(f"/aircraft/{c.id}").data


def test_hidden_designation_fact_not_shown(client, make_aircraft, make_fact):
    a = make_aircraft(model="SR-71", variant="A", tail_number="61-7960")
    make_fact(fact="Hidden one.", designations="SR-71", is_active=False)
    assert b"Hidden one." not in client.get(f"/aircraft/{a.id}").data


def test_pinned_fact_still_shows(client, make_aircraft, make_fact):
    a = make_aircraft(model="SR-71", variant="A", tail_number="61-7960")
    make_fact(fact="This exact airframe.", aircraft_id=a.id)
    assert b"This exact airframe." in client.get(f"/aircraft/{a.id}").data
