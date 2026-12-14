"""Museum events: airshows, fly-ins and flying days on the museum page.

The contract these tests hold:
  - one event can belong to several museums and is stored once;
  - PUT by slug is a full, idempotent replace, so the importer can re-run;
  - "next" is the first year not yet over; a cancelled year or an old TBA
    is never shown as upcoming, and "last held" only counts years that ran;
  - the museum page grows an Events tab only when it has events;
  - writes are admin-only; reads are public;
  - the committed data file passes the same validation the API applies.
"""

import json
from datetime import date, timedelta
from pathlib import Path

import pytest

import museum_events as mevents
from models import MuseumEvent, MuseumEventDate

ROOT = Path(__file__).resolve().parent.parent
TODAY = date.today()
NEXT_YEAR = TODAY.year + 1
LAST_YEAR = TODAY.year - 1


def _event(museum_ids, **over):
    body = {
        "name": "Test Air Show",
        "category": "airshow",
        "status": "active",
        "website": "https://example.org/show",
        "hosts": [{"museum_id": m, "role": "host"} for m in museum_ids],
        "dates": [
            {"year": LAST_YEAR, "start_date": f"{LAST_YEAR}-06-05", "end_date": f"{LAST_YEAR}-06-06"},
            {"year": NEXT_YEAR, "start_date": f"{NEXT_YEAR}-06-04", "end_date": f"{NEXT_YEAR}-06-05"},
        ],
    }
    body.update(over)
    return body


# ─────────────────────────────────────────────────────────────────────
# Validation
# ─────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("over,needle", [
    ({"hosts": []}, "at least one museum"),
    ({"hosts": [{"museum_id": 999999}]}, "Unknown museum"),
    ({"website": "javascript:alert(1)"}, "website"),
    ({"category": "rave"}, "category"),
    ({"status": "maybe"}, "status"),
    ({"name": "  "}, "name is required"),
    ({"surprise": 1}, "Unknown keys"),
    ({"dates": [{"year": NEXT_YEAR, "start_date": f"{NEXT_YEAR}-06-05",
                 "end_date": f"{NEXT_YEAR}-06-01"}]}, "ends before"),
    ({"dates": [{"year": NEXT_YEAR, "start_date": f"{NEXT_YEAR}-06-05"},
                {"year": NEXT_YEAR, "date_text": "TBA"}]}, "one row per year"),
    ({"dates": [{"year": NEXT_YEAR, "start_date": f"{TODAY.year}-06-05"}]}, "filed under"),
    ({"dates": [{"year": NEXT_YEAR}]}, "start_date or a date_text"),
    ({"dates": [{"year": NEXT_YEAR, "start_date": "05/06/2027"}]}, "ISO date"),
])
def test_validation_refuses(db_session, make_museum, over, needle):
    m = make_museum()
    clean, err = mevents.validate_event_payload(_event([m.id], **over), "test-air-show")
    assert clean is None and needle in err


@pytest.mark.parametrize("slug", ["Bad Slug", "trailing-", "-x", "a" * 81, "UPPER"])
def test_bad_slug_refused(db_session, make_museum, slug):
    m = make_museum()
    clean, err = mevents.validate_event_payload(_event([m.id]), slug)
    assert clean is None and "slug" in err


# ─────────────────────────────────────────────────────────────────────
# API: permissions, PUT semantics, shared events
# ─────────────────────────────────────────────────────────────────────

def test_writes_need_admin(manager_client, make_museum):
    m = make_museum()
    r = manager_client.put("/api/v1/events/test-air-show", json=_event([m.id]))
    assert r.status_code == 403


def test_anonymous_cannot_write(client, make_museum):
    m = make_museum()
    r = client.put("/api/v1/events/test-air-show", json=_event([m.id]))
    assert r.status_code in (401, 403)


def test_put_creates_then_is_idempotent(admin_client, make_museum):
    m = make_museum()
    r = admin_client.put("/api/v1/events/test-air-show", json=_event([m.id]))
    assert r.status_code == 201
    r = admin_client.put("/api/v1/events/test-air-show", json=_event([m.id]))
    assert r.status_code == 200
    assert MuseumEvent.query.count() == 1
    assert MuseumEventDate.query.count() == 2


def test_put_replaces_hosts_and_dates(admin_client, make_museum):
    a, b = make_museum(name="A"), make_museum(name="B")
    admin_client.put("/api/v1/events/test-air-show", json=_event([a.id, b.id]))
    body = _event([b.id], dates=[{"year": NEXT_YEAR, "date_text": f"TBA (June {NEXT_YEAR})"}])
    data = admin_client.put("/api/v1/events/test-air-show", json=body).get_json()
    assert [h["museum_id"] for h in data["hosts"]] == [b.id]
    assert [(d["year"], d["start_date"]) for d in data["dates"]] == [(NEXT_YEAR, None)]


def test_one_event_shared_by_two_museums(admin_client, client, make_museum):
    """Wings Over Houston belongs to two museums and is stored once."""
    a, b = make_museum(name="Lone Star"), make_museum(name="CAF Houston")
    admin_client.put("/api/v1/events/wings-over-houston", json=_event(
        [a.id, b.id], name="Wings Over Houston"))
    for m in (a, b):
        res = client.get(f"/api/v1/museums/{m.id}/events").get_json()["results"]
        assert [e["slug"] for e in res] == ["wings-over-houston"]
    assert MuseumEvent.query.count() == 1


def test_deleting_museum_drops_only_its_link(admin_client, db_session, make_museum):
    a, b = make_museum(name="A"), make_museum(name="B")
    admin_client.put("/api/v1/events/test-air-show", json=_event([a.id, b.id]))
    db_session.delete(a)
    db_session.commit()
    ev = MuseumEvent.query.one()
    assert [h.museum_id for h in ev.hosts] == [b.id]


def test_delete_event(admin_client, make_museum):
    m = make_museum()
    admin_client.put("/api/v1/events/test-air-show", json=_event([m.id]))
    assert admin_client.delete("/api/v1/events/test-air-show").status_code == 200
    assert MuseumEvent.query.count() == 0 and MuseumEventDate.query.count() == 0


def test_museum_events_endpoint_resolves_next_and_last(admin_client, client, make_museum):
    m = make_museum()
    admin_client.put("/api/v1/events/test-air-show", json=_event([m.id]))
    (res,) = client.get(f"/api/v1/museums/{m.id}/events").get_json()["results"]
    assert res["next_date"]["year"] == NEXT_YEAR
    assert res["last_date"]["year"] == LAST_YEAR
    assert res["upcoming"] is True


# ─────────────────────────────────────────────────────────────────────
# Next / last date rules
# ─────────────────────────────────────────────────────────────────────

def _put(admin_client, museum, **over):
    admin_client.put("/api/v1/events/test-air-show", json=_event([museum.id], **over))
    return mevents.events_for_museum(museum.id)[0]


def test_event_today_is_still_next(admin_client, make_museum):
    m = make_museum()
    it = _put(admin_client, m, dates=[{"year": TODAY.year, "start_date": (TODAY - timedelta(days=1)).isoformat(),
                                       "end_date": TODAY.isoformat()}]
              if TODAY.month > 1 or TODAY.day > 1 else
              [{"year": TODAY.year, "start_date": TODAY.isoformat()}])
    assert it["next"] is not None and it["upcoming"]


def test_cancelled_year_is_not_upcoming_and_not_last_held(admin_client, make_museum):
    """Hill AFB postponed 2026: the row stays, but it never 'happened'."""
    m = make_museum()
    it = _put(admin_client, m, dates=[
        {"year": LAST_YEAR - 1, "start_date": f"{LAST_YEAR - 1}-06-01"},
        {"year": LAST_YEAR, "start_date": f"{LAST_YEAR}-06-01", "cancelled": True},
        {"year": NEXT_YEAR, "start_date": f"{NEXT_YEAR}-05-01", "end_date": f"{NEXT_YEAR}-05-02"},
    ])
    assert it["last"].year == LAST_YEAR - 1
    assert it["next"].year == NEXT_YEAR


def test_old_tba_is_not_shown_as_next(admin_client, make_museum):
    m = make_museum()
    it = _put(admin_client, m, dates=[{"year": LAST_YEAR, "date_text": f"TBA (Summer {LAST_YEAR})"}])
    assert it["next"] is None and not it["upcoming"]


def test_tba_is_next_but_not_upcoming(admin_client, make_museum):
    m = make_museum()
    it = _put(admin_client, m, dates=[{"year": NEXT_YEAR, "date_text": f"TBA (October {NEXT_YEAR})"}])
    assert it["next"].year == NEXT_YEAR and not it["upcoming"]


def test_paused_series_never_upcoming(admin_client, make_museum):
    m = make_museum()
    it = _put(admin_client, m, status="paused")
    assert not it["upcoming"]


def test_dated_events_sort_before_tba_before_paused(admin_client, make_museum):
    m = make_museum()
    admin_client.put("/api/v1/events/c-paused", json=_event([m.id], name="C", status="paused"))
    admin_client.put("/api/v1/events/b-tba", json=_event([m.id], name="B", dates=[
        {"year": NEXT_YEAR, "date_text": "TBA"}]))
    admin_client.put("/api/v1/events/a-later", json=_event([m.id], name="A", dates=[
        {"year": NEXT_YEAR, "start_date": f"{NEXT_YEAR}-09-01"}]))
    admin_client.put("/api/v1/events/d-sooner", json=_event([m.id], name="D", dates=[
        {"year": NEXT_YEAR, "start_date": f"{NEXT_YEAR}-03-01"}]))
    order = [it["event"].slug for it in mevents.events_for_museum(m.id)]
    assert order == ["d-sooner", "a-later", "b-tba", "c-paused"]


@pytest.mark.parametrize("start,end,label", [
    ("2027-09-11", "2027-09-12", "11–12 Sep 2027"),
    ("2027-06-05", "2027-06-05", "5 Jun 2027"),
    ("2027-07-26", "2027-08-01", "26 Jul – 1 Aug 2027"),
    ("2027-12-31", "2028-01-01", "31 Dec 2027 – 1 Jan 2028"),
])
def test_date_label(start, end, label):
    d = MuseumEventDate(year=int(start[:4]), start_date=date.fromisoformat(start),
                        end_date=date.fromisoformat(end))
    assert d.label == label


# ─────────────────────────────────────────────────────────────────────
# Museum page
# ─────────────────────────────────────────────────────────────────────

def test_page_without_events_has_no_tabs(client, make_museum):
    m = make_museum()
    body = client.get(f"/museums/{m.id}").get_data(as_text=True)
    assert 'role="tablist"' not in body and 'id="events"' not in body


def test_page_with_events_has_tab_panel_and_sidebar(admin_client, client, make_museum):
    m = make_museum()
    admin_client.put("/api/v1/events/test-air-show", json=_event(
        [m.id], description="Flagship <b>show</b>"))
    body = client.get(f"/museums/{m.id}").get_data(as_text=True)
    assert 'role="tablist"' in body and 'id="events"' in body
    assert "Test Air Show" in body and f"4–5 Jun {NEXT_YEAR}" in body
    assert f"Last held 5–6 Jun {LAST_YEAR}" in body
    assert "Next event" in body
    assert "Flagship &lt;b&gt;show&lt;/b&gt;" in body          # escaped
    assert 'href="https://example.org/show"' in body


def test_page_links_partner_museum(admin_client, client, make_museum):
    a, b = make_museum(name="Alpha Museum"), make_museum(name="Bravo Museum")
    admin_client.put("/api/v1/events/test-air-show", json=_event([a.id, b.id]))
    body = client.get(f"/museums/{a.id}").get_data(as_text=True)
    assert f'href="/museums/{b.id}#events"' in body and "Bravo Museum" in body


# ─────────────────────────────────────────────────────────────────────
# The build script and the committed data file
# ─────────────────────────────────────────────────────────────────────

def _load_script(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _row(**kw):
    base = dict(museum_id="1", museum_name="M", city="Town", country="X", event_name="Show",
                event_type="Airshow", hosting_role="Host", dates_2026="2026-06-06",
                dates_2027="TBA (June 2027)", frequency="Annual", status="Active",
                event_website="https://e.org/", notes="n")
    base.update(kw)
    return base


def test_build_merges_same_event_under_two_museums():
    build = _load_script("build_events_from_csv").build
    events, _ = build([_row(museum_id="1", hosting_role="Co-host / On-site",
                            event_website="https://a.org/"),
                       _row(museum_id="2", hosting_role="Co-host / On-site",
                            event_website="https://b.org/")])
    assert len(events) == 1 and [h["museum_id"] for h in events[0]["hosts"]] == [1, 2]


def test_build_disambiguates_same_name_different_events():
    build = _load_script("build_events_from_csv").build
    events, _ = build([_row(museum_id="1", event_name="Wings and Wheels", city="Calgary"),
                       _row(museum_id="2", event_name="Wings and Wheels", city="Minot",
                            dates_2026="2026-07-15")])
    assert sorted(e["slug"] for e in events) == ["wings-and-wheels-calgary",
                                                 "wings-and-wheels-minot"]


def test_build_keeps_unmatched_out():
    build = _load_script("build_events_from_csv").build
    events, unmatched = build([_row(museum_id="")])
    assert events == [] and unmatched[0]["reason"]


@pytest.mark.parametrize("cell,expect", [
    ("2027-09-11 to 2027-09-12", ("2027-09-11", "2027-09-12", None)),
    ("2027-05-01 to 2027-05-02 (tentative)", ("2027-05-01", "2027-05-02", None)),
    ("2028 (Biennial, even years)", (None, None, "2028 (Biennial, even years)")),
    ("N/A (Biennial, odd years)", None),
])
def test_build_parses_date_cells(cell, expect):
    parse = _load_script("build_events_from_csv").parse_dates
    occ = parse(cell, 2027)
    if expect is None:
        assert occ is None
    else:
        assert (occ["start_date"], occ["end_date"], occ["date_text"]) == expect


def test_committed_file_matches_csv_and_overrides():
    """Regenerating from the raw CSV reproduces the committed JSON."""
    import csv
    mod = _load_script("build_events_from_csv")
    with open(ROOT / "data/events/raw/air_museum_airshows.csv", encoding="utf-8") as fh:
        events, unmatched = mod.build(list(csv.DictReader(fh)))
    doc = json.loads((ROOT / "data/events/museum_events.json").read_text(encoding="utf-8"))
    assert doc["events"] == json.loads(json.dumps(events))
    assert len(doc["unmatched"]) == len(unmatched)
    hill = next(e for e in doc["events"] if e["slug"] == "warriors-over-the-wasatch-air-show")
    y2026 = next(o for o in hill["occurrences"] if o["year"] == 2026)
    assert y2026["cancelled"] and y2026["start_date"] is None


def test_committed_file_passes_api_validation(db_session):
    """Every event in the file is accepted by the same rules the API uses."""
    import models
    imp = _load_script("import_events")
    doc = json.loads((ROOT / "data/events/museum_events.json").read_text(encoding="utf-8"))
    ids = {h["museum_id"] for e in doc["events"] for h in e["hosts"]}
    for i in sorted(ids):
        db_session.add(models.Museum(id=i, name=f"M{i}", city="c", country="x", region="r"))
    db_session.commit()
    slugs = set()
    for ev in doc["events"]:
        assert ev["slug"] not in slugs
        slugs.add(ev["slug"])
        clean, err = mevents.validate_event_payload(imp.payload(ev), ev["slug"])
        assert err is None, f"{ev['slug']}: {err}"


def test_importer_sees_its_own_write_as_unchanged(admin_client, make_museum):
    imp = _load_script("import_events")
    m = make_museum()
    rec = {"slug": "test-air-show", **_event([m.id]), "occurrences": _event([m.id])["dates"]}
    rec.pop("dates")
    body = imp.payload(rec)
    stored = admin_client.put("/api/v1/events/test-air-show", json=body).get_json()
    assert imp.changed_fields(stored, body) == []
    body["dates"][1]["start_date"] = f"{NEXT_YEAR}-06-11"
    body["dates"][1]["end_date"] = f"{NEXT_YEAR}-06-12"
    assert imp.changed_fields(stored, body) == ["dates"]


@pytest.mark.parametrize("label,cat", [
    ("Flying Day", "flying_day"),            # not a fly-in: "flyin" is inside "flying"
    ("Flying Display Series", "flying_day"),
    ("Fly-In / Airshow", "fly_in"),
    ("Warbird Airshow", "airshow"),
    ("Wings & Wheels / Airshow", "airshow"),
    ("Wings & Wheels", "fly_in"),
    ("Airshow & Trade Expo", "expo"),
    ("Airshow / Open House", "open_house"),
])
def test_build_category(label, cat):
    assert _load_script("build_events_from_csv").category_for(label) == cat
