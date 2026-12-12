"""How sure the register is that an aircraft is at a museum
(``aircraft_museum.presence_confidence``, ``verified_at``, ``verified_url``).

Pinned design decisions (see migrate_presence_confidence.sql):
  - confidence belongs to the museum LINK, not the airframe: the same
    aircraft can be confirmed at one site and merely reported at another;
  - the vocabulary is closed and ordered: confirmed > listed > reported >
    unverified, and every link starts unverified;
  - a confirmation goes stale: older than two years (or undated) it is
    SHOWN as 'listed', without the stored value changing;
  - the public pages say which level applies in words, never by colour alone.
"""
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

import models

ROOT = Path(__file__).resolve().parent.parent
TODAY = datetime.now(timezone.utc).date()  # the app dates in UTC


@pytest.fixture
def linked(make_aircraft, make_museum, make_link):
    a = make_aircraft(model="C-130", tail_number="55-0014")
    m = make_museum(name="Air Force Museum")
    return a, m, make_link(a, m)


def _set(link, db_session, **kw):
    for k, v in kw.items():
        setattr(link, k, v)
    db_session.commit()
    return link


class TestModel:
    def test_new_link_is_unverified(self, linked):
        _, _, link = linked
        assert link.presence_confidence == "unverified"
        d = link.to_dict()
        assert d["presence_confidence"] == "unverified"
        assert d["presence_effective"] == "unverified"
        assert d["verified_at"] is None and d["verified_url"] is None

    def test_vocabulary_is_ordered_strongest_first(self):
        assert models.PRESENCE_CONFIDENCE_ORDER == ("confirmed", "listed", "reported", "unverified")
        assert set(models.PRESENCE_CONFIDENCE_LABELS) == models.PRESENCE_CONFIDENCE_VALUES

    def test_recent_confirmation_stays_confirmed(self, linked, db_session):
        today = datetime.now(timezone.utc).date()
        link = _set(linked[2], db_session, presence_confidence="confirmed",
                    verified_at=today - timedelta(days=models.PRESENCE_STALE_DAYS))
        assert link.presence_effective(today=today) == "confirmed"
        link.verified_at = today
        assert link.presence_is_stale is False

    def test_old_confirmation_reads_as_listed(self, linked, db_session):
        link = _set(linked[2], db_session, presence_confidence="confirmed",
                    verified_at=TODAY - timedelta(days=models.PRESENCE_STALE_DAYS + 1))
        assert link.presence_effective() == "listed"
        assert link.presence_is_stale is True
        assert link.presence_confidence == "confirmed", "decay is display-only"
        assert link.to_dict()["presence_effective"] == "listed"

    def test_undated_confirmation_reads_as_listed(self, linked, db_session):
        link = _set(linked[2], db_session, presence_confidence="confirmed", verified_at=None)
        assert link.presence_effective() == "listed"

    @pytest.mark.parametrize("level", ["listed", "reported", "unverified"])
    def test_weaker_levels_do_not_decay(self, linked, db_session, level):
        link = _set(linked[2], db_session, presence_confidence=level,
                    verified_at=TODAY - timedelta(days=5000))
        assert link.presence_effective() == level


class TestWritePaths:
    @pytest.mark.parametrize("level", list(models.PRESENCE_CONFIDENCE_ORDER))
    def test_patch_accepts_each_level(self, admin_client, linked, level):
        r = admin_client.patch(f"/api/v1/exhibits/{linked[2].id}", json={
            "presence_confidence": level, "verified_at": "2026-12-01",
            "verified_url": "https://museum.example/aircraft/c-130"})
        assert r.status_code == 200, r.get_json()
        body = r.get_json()
        assert body["presence_confidence"] == level
        assert body["verified_at"] == "2026-12-01"
        assert body["verified_url"] == "https://museum.example/aircraft/c-130"

    def test_patch_normalises_case(self, admin_client, linked):
        r = admin_client.patch(f"/api/v1/exhibits/{linked[2].id}", json={"presence_confidence": " Listed "})
        assert r.status_code == 200 and r.get_json()["presence_confidence"] == "listed"

    def test_confirmed_without_a_date_is_dated_today(self, admin_client, linked):
        before = datetime.now(timezone.utc).date()
        r = admin_client.patch(f"/api/v1/exhibits/{linked[2].id}", json={"presence_confidence": "confirmed"})
        after = datetime.now(timezone.utc).date()
        assert r.status_code == 200
        assert before <= date.fromisoformat(r.get_json()["verified_at"]) <= after
        assert r.get_json()["presence_effective"] == "confirmed"

    def test_explicit_null_date_is_kept(self, admin_client, linked):
        r = admin_client.patch(f"/api/v1/exhibits/{linked[2].id}", json={
            "presence_confidence": "confirmed", "verified_at": None})
        assert r.status_code == 200
        assert r.get_json()["verified_at"] is None
        assert r.get_json()["presence_effective"] == "listed"

    @pytest.mark.parametrize("payload,field", [
        ({"presence_confidence": "probably"}, "presence_confidence"),
        ({"presence_confidence": 3}, "presence_confidence"),
        ({"verified_at": "12/01/2026"}, "verified_at"),
        ({"verified_at": "2026-02-30"}, "verified_at"),
        ({"verified_at": 20261201}, "verified_at"),
        ({"verified_at": (TODAY + timedelta(days=2)).isoformat()}, "verified_at"),
        ({"verified_url": "javascript:alert(1)"}, "verified_url"),
        ({"verified_url": "museum.example/page"}, "verified_url"),
        ({"verified_url": "https://museum.example/" + "a" * 500}, "verified_url"),
    ])
    def test_patch_rejects_bad_values(self, admin_client, linked, db_session, payload, field):
        r = admin_client.patch(f"/api/v1/exhibits/{linked[2].id}", json=payload)
        assert r.status_code == 400, r.get_json()
        fields = {e["field"] for e in r.get_json().get("errors", [])}
        assert field in fields or field in r.get_json()["error"]
        db_session.refresh(linked[2])
        assert linked[2].presence_confidence == "unverified"

    def test_patch_without_presence_fields_leaves_them_alone(self, admin_client, linked, db_session):
        _set(linked[2], db_session, presence_confidence="listed", verified_at=date(2026, 12, 1))
        r = admin_client.patch(f"/api/v1/exhibits/{linked[2].id}", json={"notes": "Hangar 2"})
        assert r.status_code == 200
        assert r.get_json()["presence_confidence"] == "listed"
        assert r.get_json()["verified_at"] == "2026-12-01"

    def test_create_with_presence(self, admin_client, make_aircraft, make_museum):
        a, m = make_aircraft(tail_number="44-1"), make_museum(name="Hangar")
        r = admin_client.post("/api/v1/exhibits", json={
            "aircraft_id": a.id, "museum_id": m.id,
            "presence_confidence": "reported", "verified_at": "2026-11-30"})
        assert r.status_code == 201, r.get_json()
        assert r.get_json()["presence_confidence"] == "reported"

    def test_create_without_presence_is_unverified(self, admin_client, make_aircraft, make_museum):
        a, m = make_aircraft(tail_number="44-2"), make_museum(name="Hangar 2")
        r = admin_client.post("/api/v1/exhibits", json={"aircraft_id": a.id, "museum_id": m.id})
        assert r.status_code == 201
        assert r.get_json()["presence_confidence"] == "unverified"

    def test_create_rejects_bad_level(self, admin_client, make_aircraft, make_museum):
        a, m = make_aircraft(tail_number="44-3"), make_museum(name="Hangar 3")
        r = admin_client.post("/api/v1/exhibits", json={
            "aircraft_id": a.id, "museum_id": m.id, "presence_confidence": "sure"})
        assert r.status_code == 400
        assert models.AircraftMuseum.query.count() == 0

    def test_viewer_cannot_write(self, viewer_client, linked):
        r = viewer_client.patch(f"/api/v1/exhibits/{linked[2].id}", json={"presence_confidence": "confirmed"})
        assert r.status_code in (401, 403)


class TestReadPaths:
    def test_aircraft_detail_api_carries_presence(self, client, linked, db_session):
        _set(linked[2], db_session, presence_confidence="confirmed", verified_at=TODAY,
             verified_url="https://museum.example/c-130")
        museum = client.get(f"/api/v1/aircraft/{linked[0].id}").get_json()["museums"][0]
        assert museum["presence_confidence"] == "confirmed"
        assert museum["presence_effective"] == "confirmed"
        assert museum["verified_url"] == "https://museum.example/c-130"
        assert museum["link_id"] == linked[2].id and museum["id"] == linked[1].id

    def test_museum_detail_api_carries_presence(self, client, linked, db_session):
        _set(linked[2], db_session, presence_confidence="reported")
        ac = client.get(f"/api/v1/museums/{linked[1].id}").get_json()["aircraft"][0]
        assert ac["presence_confidence"] == "reported"
        assert ac["id"] == linked[0].id

    def test_exhibit_list_carries_presence(self, client, linked):
        row = client.get("/api/v1/exhibits").get_json()["results"][0]
        assert row["presence_confidence"] == "unverified"


class TestSearchFilter:
    @pytest.fixture
    def spread(self, make_aircraft, make_museum, make_link, db_session):
        m = make_museum(name="Spread Museum")
        out = {}
        for tag, level, when, status in (
            ("fresh", "confirmed", TODAY, "on_display"),
            ("stale", "confirmed", TODAY - timedelta(days=models.PRESENCE_STALE_DAYS + 30), "on_display"),
            ("listed", "listed", TODAY, "on_display"),
            ("reported", "reported", None, "on_display"),
            ("unverified", "unverified", None, "on_display"),
            ("stored", "confirmed", TODAY, "in_storage"),
        ):
            a = make_aircraft(model="C-130", tail_number=tag)
            link = make_link(a, m, display_status=status)
            _set(link, db_session, presence_confidence=level, verified_at=when)
            out[tag] = a.id
        return out

    def _ids(self, client, presence):
        r = client.get("/api/v1/aircraft/search", query_string={"presence": presence, "per_page": 100})
        assert r.status_code == 200, r.get_json()
        return {a["tail_number"] for a in r.get_json()["results"]}

    def test_confirmed_means_fresh_and_public(self, client, spread):
        assert self._ids(client, "confirmed") == {"fresh"}

    def test_listed_includes_stale_confirmations(self, client, spread):
        assert self._ids(client, "listed") == {"fresh", "stale", "listed"}

    def test_reported_excludes_only_unverified(self, client, spread):
        assert self._ids(client, "reported") == {"fresh", "stale", "listed", "reported"}

    def test_no_filter_returns_everything(self, client, spread):
        r = client.get("/api/v1/aircraft/search", query_string={"per_page": 100})
        assert r.get_json()["total"] == 6

    @pytest.mark.parametrize("bad", ["unverified", "sure", "CONFIRMED!"])
    def test_bad_filter_is_400(self, client, bad):
        r = client.get("/api/v1/aircraft/search", query_string={"presence": bad})
        assert r.status_code == 400
        assert "presence" in r.get_json()["error"]

    def test_legacy_search_route_honours_filter(self, client, spread):
        r = client.get("/api/aircraft/search", query_string={"presence": "confirmed"})
        assert {a["tail_number"] for a in r.get_json()["results"]} == {"fresh"}


class TestPages:
    def test_aircraft_page_states_the_level_in_words(self, client, linked, db_session):
        _set(linked[2], db_session, presence_confidence="confirmed", verified_at=date(2026, 12, 1),
             verified_url="https://museum.example/c-130")
        html = client.get(f"/aircraft/{linked[0].id}").get_data(as_text=True)
        assert 'id="presence"' in html
        assert "Confirmed by the museum" in html
        assert "Checked December 2026" in html
        assert 'href="https://museum.example/c-130"' in html

    def test_aircraft_page_explains_a_stale_confirmation(self, client, linked, db_session):
        _set(linked[2], db_session, presence_confidence="confirmed",
             verified_at=TODAY - timedelta(days=models.PRESENCE_STALE_DAYS + 40))
        html = client.get(f"/aircraft/{linked[0].id}").get_data(as_text=True)
        assert "Type listed by the museum" in html
        assert "not re-checked in the last two years" in html

    def test_aircraft_page_never_links_an_unsafe_url(self, client, linked, db_session):
        _set(linked[2], db_session, presence_confidence="listed", verified_at=TODAY,
             verified_url="javascript:alert(1)")
        html = client.get(f"/aircraft/{linked[0].id}").get_data(as_text=True)
        assert "javascript:alert" not in html

    def test_aircraft_page_unverified(self, client, linked):
        html = client.get(f"/aircraft/{linked[0].id}").get_data(as_text=True)
        assert "Not verified" in html

    def test_museum_page_has_evidence_column_summary_and_filter(
            self, client, make_aircraft, make_museum, make_link, db_session):
        m = make_museum(name="Mixed Museum")
        for tag, level in (("A1", "confirmed"), ("A2", "reported"), ("A3", "reported")):
            link = make_link(make_aircraft(tail_number=tag), m)
            _set(link, db_session, presence_confidence=level, verified_at=TODAY)
        html = client.get(f"/museums/{m.id}").get_data(as_text=True)
        assert "<th>Evidence</th>" in html
        assert re.search(r"1 confirmed", html) and re.search(r"2 reported", html)
        assert 'id="presence-only"' in html
        assert html.count('data-presence="reported"') == 2

    def test_museum_page_hides_filter_when_it_would_do_nothing(
            self, client, make_aircraft, make_museum, make_link, db_session):
        m = make_museum(name="All Confirmed")
        link = make_link(make_aircraft(tail_number="B1"), m)
        _set(link, db_session, presence_confidence="confirmed", verified_at=TODAY)
        html = client.get(f"/museums/{m.id}").get_data(as_text=True)
        assert 'id="presence-only"' not in html

    def test_search_page_has_confirmed_only_checkbox(self, client):
        html = client.get("/aircraft").get_data(as_text=True)
        assert 'id="presence-confirmed"' in html


class TestMigration:
    def test_migration_is_guarded_and_matches_the_model(self):
        sql = (ROOT / "migrate_presence_confidence.sql").read_text()
        assert "information_schema.COLUMNS" in sql and "PREPARE stmt" in sql
        enum = re.search(r"ENUM\(([^)]*)\)", sql).group(1)
        assert tuple(v.strip(" '") for v in enum.split(",")) == models.PRESENCE_CONFIDENCE_ORDER
        assert "DEFAULT 'unverified'" in sql

    def test_schema_sql_has_the_columns(self):
        schema = (ROOT / "schema.sql").read_text()
        block = schema[schema.index("CREATE TABLE IF NOT EXISTS aircraft_museum"):]
        block = block[:block.index(") ENGINE")]
        for col in ("presence_confidence", "verified_at", "verified_url"):
            assert col in block


class TestBulkEndpoint:
    URL = "/api/v1/exhibits/presence"

    def _row(self, link, **kw):
        row = {"id": link.id, "aircraft_id": link.aircraft_id, "museum_id": link.museum_id,
               "expect": "unverified", "presence_confidence": "confirmed",
               "verified_at": "2026-12-08", "verified_url": "https://museum.example/a"}
        row.update(kw)
        return row

    def test_updates_matching_rows(self, admin_client, linked, db_session):
        r = admin_client.post(self.URL, json={"updates": [self._row(linked[2])]})
        assert r.status_code == 200, r.get_json()
        assert r.get_json()["updated"] == 1
        db_session.refresh(linked[2])
        assert linked[2].presence_confidence == "confirmed"
        assert linked[2].verified_at == date(2026, 12, 8)

    def test_dry_run_writes_nothing(self, admin_client, linked, db_session):
        r = admin_client.post(self.URL, json={"updates": [self._row(linked[2])], "dry_run": True})
        assert r.get_json() == {"dry_run": True, "updated": 1, "skipped": 0, "skipped_rows": []}
        db_session.expire_all()
        assert models.AircraftMuseum.query.get(linked[2].id).presence_confidence == "unverified"

    def test_guard_skips_a_link_edited_since(self, admin_client, linked, db_session):
        _set(linked[2], db_session, presence_confidence="listed")
        r = admin_client.post(self.URL, json={"updates": [self._row(linked[2])]})
        assert r.get_json()["updated"] == 0
        assert r.get_json()["skipped_rows"][0]["reason"] == "presence is now listed"

    def test_guard_skips_a_relinked_exhibit(self, admin_client, linked, make_museum):
        other = make_museum(name="Elsewhere")
        r = admin_client.post(self.URL, json={"updates": [self._row(linked[2], museum_id=other.id)]})
        assert r.get_json()["updated"] == 0
        assert "different" in r.get_json()["skipped_rows"][0]["reason"]

    def test_rerun_is_a_no_op(self, admin_client, linked):
        body = {"updates": [self._row(linked[2])]}
        assert admin_client.post(self.URL, json=body).get_json()["updated"] == 1
        again = admin_client.post(self.URL, json=body).get_json()
        assert again["updated"] == 0 and again["skipped"] == 1

    def test_missing_exhibit_is_skipped(self, admin_client, linked):
        row = self._row(linked[2], id=99999)
        r = admin_client.post(self.URL, json={"updates": [row]})
        assert r.get_json()["skipped_rows"][0]["reason"] == "no such exhibit"

    @pytest.mark.parametrize("bad", [
        {"presence_confidence": "sure"}, {"expect": "maybe"}, {"id": None},
        {"verified_url": "ftp://x"}, {"verified_at": "yesterday"},
    ])
    def test_one_invalid_row_blocks_the_whole_request(self, admin_client, linked, make_aircraft,
                                                       make_museum, make_link, db_session, bad):
        good_link = make_link(make_aircraft(tail_number="OK1"), make_museum(name="OK"))
        r = admin_client.post(self.URL, json={"updates": [self._row(good_link), self._row(linked[2], **bad)]})
        assert r.status_code == 400
        db_session.expire_all()
        assert models.AircraftMuseum.query.get(good_link.id).presence_confidence == "unverified"

    def test_presence_is_required(self, admin_client, linked):
        row = self._row(linked[2]); del row["presence_confidence"]
        assert admin_client.post(self.URL, json={"updates": [row]}).status_code == 400

    @pytest.mark.parametrize("body", [{}, {"updates": []}, {"updates": "x"}, {"updates": [{}], "dry_run": "yes"}])
    def test_bad_envelope(self, admin_client, body):
        assert admin_client.post(self.URL, json=body).status_code == 400

    def test_size_cap(self, admin_client, linked):
        rows = [self._row(linked[2])] * 1001
        assert admin_client.post(self.URL, json={"updates": rows}).status_code == 400

    def test_admin_only(self, viewer_client, linked):
        r = viewer_client.post(self.URL, json={"updates": [self._row(linked[2])]})
        assert r.status_code in (401, 403)

    def test_anonymous_rejected(self, client, linked):
        r = client.post(self.URL, json={"updates": [self._row(linked[2])]})
        assert r.status_code in (401, 403)
