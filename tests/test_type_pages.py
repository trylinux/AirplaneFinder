"""Public type pages: /types and /types/<slug> ("every surviving P-51").

A type page lists every airframe that answers to one AircraftType record —
the same matching the airframe page uses, run in the other direction:
  - a base type claims every airframe whose model normalises to its key,
    whatever the variant;
  - an alias claims airframes catalogued under another designation;
  - a manufacturer-scoped type never claims another maker's airframe;
  - unpublished types have no public page.
"""
import pytest

import models


def _type(db_session, model, variant=None, slug=None, scope="", published=True, **kw):
    t = models.AircraftType(
        model=model, variant=variant, slug=slug or model.lower(),
        display_name=kw.pop("display_name", f"Test {model}"),
        description=kw.pop("description", "A type write-up.\n\nSecond paragraph."),
        manufacturer=kw.pop("manufacturer", None), model_name=kw.pop("model_name", None),
        manufacturer_scope=scope, is_published=published, **kw,
    )
    t.sync_key()
    db_session.add(t)
    db_session.commit()
    return t


@pytest.fixture
def mustangs(db_session, make_aircraft, make_museum, make_link):
    t = _type(db_session, "P-51", slug="p-51", manufacturer="North American",
              model_name="Mustang", number_built=15686, first_flight_year=1940)
    shown = make_aircraft(manufacturer="North American", model="P-51", variant="D",
                          tail_number="44-74936", aircraft_name="Test Belle")
    stored = make_aircraft(manufacturer="North American", model="P-51", variant="A",
                           tail_number="43-6251")
    other = make_aircraft(manufacturer="Lockheed", model="P-38", variant="L",
                          tail_number="44-27183")
    m = make_museum(name="Register Air Museum", city="Dayton", country="United States")
    hidden = make_museum(name="Back Hangar Store")
    make_link(shown, m)
    make_link(stored, hidden, display_status="in_storage")
    make_link(other, m)
    return t, shown, stored, other, m


def test_type_page_lists_every_airframe_of_the_type(client, mustangs):
    t, shown, stored, other, m = mustangs
    r = client.get("/types/p-51")
    assert r.status_code == 200
    body = r.get_data(as_text=True)
    assert "Every surviving P-51" in body
    assert "44-74936" in body and "43-6251" in body, "both variants belong to the base type"
    assert "44-27183" not in body, "a P-38 is not a P-51"
    assert f"/aircraft/{shown.id}" in body
    assert "Register Air Museum" in body


def test_type_page_does_not_advertise_non_public_sites(client, mustangs):
    body = client.get("/types/p-51").get_data(as_text=True)
    assert "Back Hangar Store" not in body
    assert "Not on public display" in body


def test_unknown_and_unpublished_types_are_404(client, db_session):
    _type(db_session, "F-86", slug="f-86", published=False)
    assert client.get("/types/f-86").status_code == 404
    assert client.get("/types/no-such-type").status_code == 404


def test_alias_designations_reach_the_type(client, db_session, make_aircraft):
    t = _type(db_session, "T-6", slug="t-6")
    alias = models.AircraftTypeAlias(type_id=t.id, designation="SNJ")
    alias.sync_key()
    db_session.add(alias)
    db_session.commit()
    make_aircraft(manufacturer="North American", model="SNJ", variant="5", tail_number="90917")
    assert "90917" in client.get("/types/t-6").get_data(as_text=True)


def test_scoped_type_never_claims_another_makers_airframe(client, db_session, make_aircraft):
    _type(db_session, "S-2", slug="s-2-grumman", scope="Grumman")
    make_aircraft(manufacturer="Grumman", model="S-2", variant="F", tail_number="136691")
    make_aircraft(manufacturer="Pitts", model="S-2", variant="B", tail_number="N260Y")
    body = client.get("/types/s-2-grumman").get_data(as_text=True)
    assert "136691" in body
    assert "N260Y" not in body


def test_types_index_counts_airframes(client, mustangs):
    body = client.get("/types").get_data(as_text=True)
    assert 'href="/types/p-51"' in body
    row = body[body.index('href="/types/p-51"'):]
    row = row[:row.index("</tr>")]
    assert ">2<" in row, "two P-51s in the register"


def test_home_page_shows_the_numbers_and_the_type_index(client, mustangs):
    body = client.get("/").get_data(as_text=True)
    assert 'href="/types/p-51"' in body
    assert "Where every preserved aircraft <em>is.</em>" in body


def test_airframe_page_links_to_its_type_and_siblings(client, mustangs):
    t, shown, stored, *_ = mustangs
    body = client.get(f"/aircraft/{shown.id}").get_data(as_text=True)
    assert 'href="/types/p-51"' in body
    assert "43-6251" in body, "the other P-51 is listed as a sibling"


@pytest.mark.parametrize("path", ["/", "/aircraft", "/museums", "/types", "/facts", "/near-me", "/login"])
def test_public_pages_use_the_register_shell(client, path):
    body = client.get(path).get_data(as_text=True)
    assert "register-layout" in body
    assert "airplane<span>.</span>museum" in body
    assert "Aircraft Finder" not in body
    assert "fonts.googleapis.com" not in body, "public fonts are self-hosted"


def test_static_assets_are_served_by_the_app_under_assets(client):
    """Production nginx serves a stale /static/ directory; assets must not
    route through it. See create_app()."""
    body = client.get("/").get_data(as_text=True)
    assert 'href="/assets/css/style.css' in body
    assert "/static/" not in body
    r = client.get("/assets/css/style.css")
    assert r.status_code == 200 and b"Hangar" in r.data
    r = client.get("/assets/fonts/barlow-condensed-latin-600-normal.woff2")
    assert r.status_code == 200
