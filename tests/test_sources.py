"""Sources and citations — every record says where it came from.

The contract these tests hold:
  - a source is registered once and cited many times; citations are keyed so
    re-sending the same list is a no-op, which is what makes the bulk applier
    safe to re-run;
  - PUT replaces a record's list rather than appending;
  - bulk_cite is all-or-nothing: one bad record rejects the batch and writes
    nothing;
  - URLs are http(s) only — a citation link is rendered as an href on a
    public page, so javascript: must never get through;
  - record-level and batch-level citations are printed separately on the
    page, because "consulted for this airframe" and "used by the batch this
    airframe came from" are different claims;
  - rewritten prose renders as paragraphs and is never split on semicolons,
    while old note-style descriptions still are.
"""

import pytest
from sqlalchemy import text

from citations import description_paragraphs
from models import AircraftCitation, MuseumCitation, Source, citation_key


@pytest.fixture
def sources(db_session):
    rp = Source(slug="russianplanes", name="russianplanes.net", kind="database",
                homepage_url="https://russianplanes.net/")
    av = Source(slug="aerial-visuals", name="Aerial Visuals Airframe Dossier",
                kind="database", homepage_url="https://www.aerialvisuals.ca/")
    nm = Source(slug="nmusaf-loans", name="NMUSAF loan list", kind="official")
    db_session.add_all([rp, av, nm])
    db_session.commit()
    return {"rp": rp, "av": av, "nm": nm}


# ── description rendering ────────────────────────────────────────────

def test_prose_with_one_semicolon_is_not_split():
    text = "Flown by the 4th Fighter Wing; later used as an instructional airframe."
    assert description_paragraphs(text) == [text]


def test_blank_lines_make_paragraphs_and_win_over_semicolons():
    text = "First paragraph; with a clause; and another.\n\nSecond paragraph."
    assert description_paragraphs(text) == [
        "First paragraph; with a clause; and another.", "Second paragraph."]


def test_unrewritten_note_style_still_splits():
    assert description_paragraphs("c/n 328; 4453rd CCTW; NMUSAF loan") == [
        "c/n 328", "4453rd CCTW", "NMUSAF loan"]


def test_empty_description():
    assert description_paragraphs(None) == []
    assert description_paragraphs("   ") == []


# ── registry ─────────────────────────────────────────────────────────

def test_create_source_requires_admin(manager_client):
    r = manager_client.post("/api/v1/sources", json={"slug": "x", "name": "X"})
    assert r.status_code == 403


def test_create_source_and_conflict(admin_client):
    r = admin_client.post("/api/v1/sources", json={
        "slug": "ADF-Serials", "name": "ADF Serials", "kind": "registry",
        "homepage_url": "https://www.adf-serials.com.au/"})
    assert r.status_code == 201
    assert r.get_json()["slug"] == "adf-serials"
    r = admin_client.post("/api/v1/sources", json={"slug": "adf-serials", "name": "dup"})
    assert r.status_code == 409
    assert r.get_json()["source"]["name"] == "ADF Serials"


@pytest.mark.parametrize("payload", [
    {"slug": "bad slug", "name": "x"},
    {"slug": "123", "name": "x"},
    {"slug": "ok", "name": "x", "kind": "blog"},
    {"slug": "ok", "name": "x", "homepage_url": "javascript:alert(1)"},
    {"name": "no slug"},
])
def test_create_source_rejects(admin_client, payload):
    assert admin_client.post("/api/v1/sources", json=payload).status_code == 400


def test_list_sources_counts_citations(client, db_session, sources, make_aircraft):
    a = make_aircraft(tail_number="01")
    db_session.add(AircraftCitation(aircraft_id=a.id, source_id=sources["rp"].id,
                                    citation_key=citation_key(sources["rp"].id)))
    db_session.commit()
    rows = {s["slug"]: s for s in client.get("/api/v1/sources").get_json()["results"]}
    assert rows["russianplanes"]["aircraft_citations"] == 1
    assert rows["aerial-visuals"]["aircraft_citations"] == 0


# ── per-record PUT ───────────────────────────────────────────────────

def test_put_replaces_and_is_idempotent(manager_client, sources, make_aircraft):
    a = make_aircraft(tail_number="62-4449")
    body = {"sources": [
        {"source": "aerial-visuals", "url": "https://www.aerialvisuals.ca/AirframeDossier.php?Serial=1",
         "title": "Airframe dossier", "source_date": "2025-10"},
        {"source": "nmusaf-loans", "title": "2016 loan list", "source_date": "2016", "basis": "batch"},
    ]}
    r = manager_client.put(f"/api/v1/aircraft/{a.id}/sources", json=body)
    assert r.status_code == 200, r.get_json()
    first_ids = sorted(c["id"] for c in r.get_json()["sources"])
    r = manager_client.put(f"/api/v1/aircraft/{a.id}/sources", json=body)
    assert sorted(c["id"] for c in r.get_json()["sources"]) == first_ids
    assert AircraftCitation.query.filter_by(aircraft_id=a.id).count() == 2

    r = manager_client.put(f"/api/v1/aircraft/{a.id}/sources",
                           json={"sources": [{"source": "russianplanes"}]})
    got = r.get_json()["sources"]
    assert [c["source"] for c in got] == ["russianplanes"]
    # No page url: falls back to the source's homepage for the link.
    assert got[0]["url"] == "https://russianplanes.net/" and got[0]["page_url"] is None


def test_put_collapses_duplicates_in_one_list(manager_client, sources, make_aircraft):
    a = make_aircraft(tail_number="02")
    item = {"source": "russianplanes", "title": "Registry card"}
    r = manager_client.put(f"/api/v1/aircraft/{a.id}/sources", json={"sources": [item, dict(item)]})
    assert len(r.get_json()["sources"]) == 1


@pytest.mark.parametrize("item", [
    {"source": "nope"},
    {"source": "russianplanes", "url": "javascript:alert(1)"},
    {"source": "russianplanes", "url": "ftp://example.com/x"},
    {"source": "russianplanes", "source_date": "Nov 2024"},
    {"source": "russianplanes", "source_date": "2024-13"},
    {"source": "russianplanes", "basis": "guess"},
])
def test_put_rejects_bad_citation(manager_client, sources, make_aircraft, item):
    a = make_aircraft(tail_number="03")
    r = manager_client.put(f"/api/v1/aircraft/{a.id}/sources", json={"sources": [item]})
    assert r.status_code == 400
    assert AircraftCitation.query.filter_by(aircraft_id=a.id).count() == 0


def test_put_requires_readwrite(viewer_client, sources, make_aircraft):
    a = make_aircraft(tail_number="04")
    r = viewer_client.put(f"/api/v1/aircraft/{a.id}/sources", json={"sources": []})
    assert r.status_code == 403


def test_museum_put_and_get(manager_client, client, sources, make_museum):
    m = make_museum(name="Monino")
    r = manager_client.put(f"/api/v1/museums/{m.id}/sources",
                           json={"sources": [{"source": "russianplanes", "source_date": "2026-09"}]})
    assert r.status_code == 200
    detail = client.get(f"/api/v1/museums/{m.id}").get_json()
    assert detail["sources"][0]["source"] == "russianplanes"


def test_aircraft_detail_api_includes_sources(manager_client, client, sources, make_aircraft):
    a = make_aircraft(tail_number="05")
    manager_client.put(f"/api/v1/aircraft/{a.id}/sources", json={"sources": [{"source": "russianplanes"}]})
    assert client.get(f"/api/v1/aircraft/{a.id}").get_json()["sources"][0]["source_name"] == "russianplanes.net"


def test_deleting_aircraft_cascades_citations(admin_client, db_session, sources, make_aircraft):
    a = make_aircraft(tail_number="06")
    admin_client.put(f"/api/v1/aircraft/{a.id}/sources", json={"sources": [{"source": "russianplanes"}]})
    assert admin_client.delete(f"/api/v1/aircraft/{a.id}").status_code == 200
    assert AircraftCitation.query.count() == 0


# ── bulk ─────────────────────────────────────────────────────────────

def test_bulk_cite_writes_both_groups(admin_client, sources, make_aircraft, make_museum):
    a1, a2 = make_aircraft(tail_number="10"), make_aircraft(tail_number="11")
    m = make_museum()
    body = {"aircraft": {str(a1.id): [{"source": "russianplanes"}],
                         str(a2.id): [{"source": "aerial-visuals"}, {"source": "nmusaf-loans", "basis": "batch"}]},
            "museums": {str(m.id): [{"source": "nmusaf-loans", "basis": "batch"}]}}
    dry = admin_client.post("/api/v1/sources/bulk_cite", json={**body, "dry_run": True})
    assert dry.get_json() == {"dry_run": True, "records": 3, "citations": 4}
    assert AircraftCitation.query.count() == 0
    r = admin_client.post("/api/v1/sources/bulk_cite", json=body)
    assert r.status_code == 200 and r.get_json()["citations"] == 4
    assert AircraftCitation.query.count() == 3 and MuseumCitation.query.count() == 1
    # Re-run converges.
    admin_client.post("/api/v1/sources/bulk_cite", json=body)
    assert AircraftCitation.query.count() == 3


def test_bulk_cite_is_all_or_nothing(admin_client, sources, make_aircraft):
    a = make_aircraft(tail_number="12")
    r = admin_client.post("/api/v1/sources/bulk_cite", json={"aircraft": {
        str(a.id): [{"source": "russianplanes"}],
        "999999": [{"source": "russianplanes"}],
    }})
    assert r.status_code == 400
    assert r.get_json()["errors"][0]["id"] == 999999
    assert AircraftCitation.query.count() == 0


def test_bulk_cite_requires_admin(manager_client, sources, make_aircraft):
    a = make_aircraft(tail_number="13")
    r = manager_client.post("/api/v1/sources/bulk_cite",
                            json={"aircraft": {str(a.id): [{"source": "russianplanes"}]}})
    assert r.status_code == 403


def test_bulk_cite_caps_batch(admin_client, sources):
    body = {"aircraft": {str(i): [] for i in range(1, 502)}}
    assert admin_client.post("/api/v1/sources/bulk_cite", json=body).status_code == 400


# ── pages ────────────────────────────────────────────────────────────

def test_aircraft_page_separates_record_and_batch(manager_client, client, sources,
                                                  make_aircraft):
    a = make_aircraft(tail_number="20", description="First paragraph.\n\nSecond; still second.")
    manager_client.put(f"/api/v1/aircraft/{a.id}/sources", json={"sources": [
        {"source": "aerial-visuals", "title": "Airframe dossier", "source_date": "2025-10-24",
         "url": "https://www.aerialvisuals.ca/AirframeDossier.php?Serial=1"},
        {"source": "nmusaf-loans", "basis": "batch"},
    ]})
    html = client.get(f"/aircraft/{a.id}").get_data(as_text=True)
    assert 'id="sources"' in html
    assert "Aerial Visuals Airframe Dossier" in html and "24 Oct 2025" in html
    assert "Also compiled from" in html and "NMUSAF loan list" in html
    assert "<p class=\"d-prose\">Second; still second.</p>" in html


def test_page_without_citations_has_no_sources_section(client, make_aircraft):
    a = make_aircraft(tail_number="21")
    assert 'id="sources"' not in client.get(f"/aircraft/{a.id}").get_data(as_text=True)


def test_museum_page_shows_sources(manager_client, client, sources, make_museum):
    m = make_museum(name="Castle Air Museum")
    manager_client.put(f"/api/v1/museums/{m.id}/sources",
                       json={"sources": [{"source": "aerial-visuals", "title": "Location dossier"}]})
    html = client.get(f"/museums/{m.id}").get_data(as_text=True)
    assert "Location dossier" in html


# ── deploy window: code live before migrate_sources.sql ─────────────

def test_pages_render_before_migration(client, db_session, make_aircraft, make_museum):
    """Autodeploy runs on merge; the migration is applied by hand. Until it
    is, detail pages must render (without sources) rather than 500."""
    a = make_aircraft(tail_number="30")
    m = make_museum(name="Pre-migration Museum")
    for t in ("aircraft_citations", "museum_citations", "sources"):
        db_session.execute(text(f"DROP TABLE {t}"))
    db_session.commit()
    assert client.get(f"/aircraft/{a.id}").status_code == 200
    assert client.get(f"/museums/{m.id}").status_code == 200
    assert client.get(f"/api/v1/aircraft/{a.id}").get_json()["sources"] == []
    assert client.get(f"/api/v1/museums/{m.id}").get_json()["sources"] == []
