"""Partial airframes and replicas (``aircraft.completeness``, ``is_replica``).

A nose section, a fuselage, a recovered wreck or a replica is a real exhibit
and stays in the register, but it is not a surviving aircraft. The bug that
prompted the columns: the Concorde page read 19 survivors of a type with 18,
because Hermeskeil's wooden replica and a test fuselage section were counted
with 17 real airframes.

  - blank/absent means an original, complete airframe, so nothing written
    before the columns existed changes meaning;
  - completeness is a closed vocabulary on every write path;
  - the two are independent: a replica can be complete, a part can be original;
  - anything that is not an original, complete airframe is LISTED everywhere
    and COUNTED nowhere.
"""
import json

import pytest

import models
from tests.test_type_pages import _type


PARTIAL = sorted(models.AIRFRAME_COMPLETENESS_VALUES - {"complete"})


class TestDefault:
    def test_new_record_is_complete(self, make_aircraft):
        a = make_aircraft(tail_number="55-0014")
        assert a.completeness == "complete"
        assert a.is_partial is False
        assert a.to_dict()["completeness"] == "complete"
        assert a.is_replica is False and a.to_dict()["is_replica"] is False
        assert a.counts_as_airframe is True and a.extent_label is None

    def test_api_create_without_the_field_is_complete(self, admin_client):
        r = admin_client.post("/api/v1/aircraft", json={
            "manufacturer": "Lockheed", "model": "C-130", "tail_number": "55-0014"})
        assert r.status_code == 201, r.get_json()
        assert r.get_json()["completeness"] == "complete"
        assert r.get_json()["is_replica"] is False

    def test_bulk_import_row_without_the_column_is_complete(self, admin_client, db_session):
        r = admin_client.post("/api/v1/aircraft/bulk_import", json={
            "format": "json", "data": json.dumps([{"manufacturer": "Lockheed", "model": "C-130", "tail_number": "55-0014"}])})
        assert r.get_json()["created"] == 1, r.get_json()
        assert models.Aircraft.query.one().completeness == "complete"


class TestReplicaWritePaths:
    @pytest.mark.parametrize("value", [True, "true", "yes", "1", "TRUE"])
    def test_api_create_accepts_json_and_csv_spellings(self, admin_client, value):
        r = admin_client.post("/api/v1/aircraft", json={
            "manufacturer": "BAC", "model": "Concorde", "is_replica": value})
        assert r.status_code == 201, r.get_json()
        assert r.get_json()["is_replica"] is True
        assert r.get_json()["completeness"] == "complete", "a replica can be whole"

    @pytest.mark.parametrize("value", [False, "false", "no", "0", "", None])
    def test_falsy_spellings_are_not_a_replica(self, admin_client, value):
        r = admin_client.post("/api/v1/aircraft", json={
            "manufacturer": "BAC", "model": "Concorde", "is_replica": value})
        assert r.status_code == 201, r.get_json()
        assert r.get_json()["is_replica"] is False

    @pytest.mark.parametrize("bad", ["replica", "maybe", 2, ["true"]])
    def test_api_rejects_anything_else(self, admin_client, bad):
        r = admin_client.post("/api/v1/aircraft", json={
            "manufacturer": "BAC", "model": "Concorde", "is_replica": bad})
        assert r.status_code == 400
        assert models.Aircraft.query.count() == 0

    def test_patch_sets_and_clears_it(self, admin_client, make_aircraft):
        a = make_aircraft(manufacturer="BAC", model="Concorde")
        r = admin_client.patch(f"/api/v1/aircraft/{a.id}", json={"is_replica": True})
        assert r.status_code == 200, r.get_json()
        assert r.get_json()["is_replica"] is True
        r = admin_client.patch(f"/api/v1/aircraft/{a.id}", json={"is_replica": False})
        assert r.status_code == 200, r.get_json()
        assert r.get_json()["is_replica"] is False

    def test_patching_another_field_leaves_it_alone(self, admin_client, make_aircraft):
        a = make_aircraft(manufacturer="BAC", model="Concorde", is_replica=True)
        r = admin_client.patch(f"/api/v1/aircraft/{a.id}", json={"description": "Wooden."})
        assert r.status_code == 200, r.get_json()
        assert r.get_json()["is_replica"] is True

    def test_the_admin_form_sends_strings(self, admin_client, make_aircraft):
        a = make_aircraft(manufacturer="BAC", model="Concorde")
        r = admin_client.put(f"/api/v1/aircraft/{a.id}", json={
            "manufacturer": "BAC", "model": "Concorde",
            "completeness": "cockpit", "is_replica": "true"})
        assert r.status_code == 200, r.get_json()
        assert (r.get_json()["completeness"], r.get_json()["is_replica"]) == ("cockpit", True)

    def test_bulk_import_carries_it(self, admin_client):
        r = admin_client.post("/api/v1/aircraft/bulk_import", json={
            "format": "csv",
            "data": "manufacturer,model,is_replica,completeness\nBAC,Concorde,true,\n"})
        assert r.get_json()["created"] == 1, r.get_json()
        a = models.Aircraft.query.one()
        assert (a.is_replica, a.completeness) == (True, "complete")

    def test_labels(self, make_aircraft):
        whole = make_aircraft(manufacturer="BAC", model="Concorde", is_replica=True)
        nose = make_aircraft(manufacturer="BAC", model="Concorde", is_replica=True,
                             completeness="cockpit")
        assert whole.extent_label == "Replica" and not whole.counts_as_airframe
        assert nose.extent_label == "Replica · Cockpit / nose section"


class TestWritePaths:
    @pytest.mark.parametrize("value", PARTIAL)
    def test_api_create_accepts_each_value(self, admin_client, value):
        r = admin_client.post("/api/v1/aircraft", json={
            "manufacturer": "BAC", "model": "Concorde", "completeness": value})
        assert r.status_code == 201, r.get_json()
        assert r.get_json()["completeness"] == value

    def test_value_is_case_insensitive(self, admin_client):
        r = admin_client.post("/api/v1/aircraft", json={
            "manufacturer": "BAC", "model": "Concorde", "completeness": "Cockpit"})
        assert r.status_code == 201, r.get_json()
        assert r.get_json()["completeness"] == "cockpit"

    @pytest.mark.parametrize("bad", ["nose", "partial", "replica", 3, ["cockpit"]])
    def test_api_rejects_anything_else(self, admin_client, bad):
        r = admin_client.post("/api/v1/aircraft", json={
            "manufacturer": "BAC", "model": "Concorde", "completeness": bad})
        assert r.status_code == 400
        assert models.Aircraft.query.count() == 0

    def test_patch_sets_and_clears_it(self, admin_client, make_aircraft):
        a = make_aircraft(manufacturer="BAC", model="Concorde")
        r = admin_client.patch(f"/api/v1/aircraft/{a.id}", json={"completeness": "section"})
        assert r.status_code == 200, r.get_json()
        assert r.get_json()["completeness"] == "section"
        # Blank puts it back to the default rather than writing NULL.
        r = admin_client.patch(f"/api/v1/aircraft/{a.id}", json={"completeness": ""})
        assert r.status_code == 200, r.get_json()
        assert r.get_json()["completeness"] == "complete"

    def test_patching_another_field_leaves_it_alone(self, admin_client, make_aircraft):
        a = make_aircraft(manufacturer="BAC", model="Concorde", completeness="cockpit")
        r = admin_client.patch(f"/api/v1/aircraft/{a.id}", json={"description": "A nose."})
        assert r.status_code == 200, r.get_json()
        assert r.get_json()["completeness"] == "cockpit"

    def test_patch_rejects_a_bad_value(self, admin_client, make_aircraft):
        a = make_aircraft(manufacturer="BAC", model="Concorde")
        r = admin_client.patch(f"/api/v1/aircraft/{a.id}", json={"completeness": "bits"})
        assert r.status_code == 400
        assert models.db.session.get(models.Aircraft, a.id).completeness == "complete"

    def test_bulk_import_carries_it(self, admin_client):
        r = admin_client.post("/api/v1/aircraft/bulk_import", json={
            "format": "json", "data": json.dumps([{"manufacturer": "BAC", "model": "Concorde", "completeness": "cockpit",
             "description": "Replica nose."}])})
        assert r.get_json()["created"] == 1, r.get_json()
        assert models.Aircraft.query.one().completeness == "cockpit"

    def test_bulk_import_rejects_a_bad_value(self, admin_client):
        r = admin_client.post("/api/v1/aircraft/bulk_import", json={
            "format": "json", "data": json.dumps([{"manufacturer": "BAC", "model": "Concorde", "completeness": "most of it"}])})
        body = r.get_json()
        assert body.get("created", 0) == 0
        assert models.Aircraft.query.count() == 0
        assert any(e["field"] == "completeness" for e in body["errors"])


@pytest.fixture
def concordes(db_session, make_aircraft, make_museum, make_link):
    """Two real airframes, a cockpit, a fuselage section and a whole replica."""
    t = _type(db_session, "Concorde", slug="concorde", manufacturer="Aérospatiale/BAC",
              number_built=20, first_flight_year=1969)
    m = make_museum(name="Brooklands Museum", city="Weybridge", country="United Kingdom")
    fr = make_museum(name="Aeroscopia", city="Blagnac", country="France")
    de = make_museum(name="Nose Hall", city="Speyer", country="Germany")
    whole = [make_aircraft(manufacturer="BAC", model="Concorde", tail_number="G-BBDG"),
             make_aircraft(manufacturer="Aérospatiale", model="Concorde", tail_number="F-BVFC")]
    nose = make_aircraft(manufacturer="Aérospatiale/BAC", model="Concorde",
                         completeness="cockpit", description="Replica nose.")
    barrel = make_aircraft(manufacturer="Aérospatiale", model="Concorde",
                           completeness="section", description="Test fuselage section.")
    make_link(whole[0], m)
    make_link(whole[1], fr)
    make_link(nose, de)
    make_link(barrel, fr)
    wooden = make_aircraft(manufacturer="Aérospatiale/BAC", model="Concorde",
                           aircraft_name="Wooden One", is_replica=True)
    make_link(wooden, make_museum(name="Flugausstellung", city="Hermeskeil", country="Germany"))
    return t, whole, nose, barrel


class TestCounts:
    def test_type_page_counts_only_complete_airframes(self, client, concordes):
        t, whole, nose, barrel = concordes
        body = client.get("/types/concorde").get_data(as_text=True)
        assert 'built, <span class="num">2</span> are in the register' in body
        assert '<span class="num">2</span> on public display' in body
        # Germany holds only a nose and a replica, so it is not a country with one.
        assert "in 2 countries" in body

    def test_type_page_still_lists_the_partial_ones(self, client, concordes):
        t, whole, nose, barrel = concordes
        body = client.get("/types/concorde").get_data(as_text=True)
        assert f"/aircraft/{nose.id}" in body and f"/aircraft/{barrel.id}" in body
        assert 'id="partial-note"' in body
        assert 'data-partial="cockpit"' in body and 'data-partial="section"' in body
        assert "Cockpit / nose section" in body
        # A complete replica is listed with them, not with the survivors.
        assert 'data-partial="replica"' in body and "Wooden One" in body
        assert '<span class="num">3</span> entries are listed below' in body
        # ...after every complete airframe.
        assert body.index("F-BVFC") < body.index('data-partial=')
        assert body.index("G-BBDG") < body.index('data-partial=')

    def test_no_partial_note_when_there_are_none(self, client, db_session, make_aircraft):
        _type(db_session, "P-51", slug="p-51")
        make_aircraft(manufacturer="North American", model="P-51", tail_number="44-74936")
        body = client.get("/types/p-51").get_data(as_text=True)
        assert 'id="partial-note"' not in body and "data-partial" not in body

    def test_types_index_and_front_page_count(self, client, concordes):
        import app as app_module
        t = concordes[0]
        assert app_module._type_airframe_counts() == {t.id: 2}
        assert len(app_module._type_airframe_ids([t])[t.id]) == 5, "listing keeps all five"

    def test_learn_and_fact_counts_use_complete_airframes(self, concordes):
        import app as app_module
        t = concordes[0]
        assert len(app_module._complete_type_airframe_ids([t])[t.id]) == 2
        keys = [models.type_match_key("Concorde")]
        assert len(app_module._airframe_ids_for_keys(keys)) == 5
        assert len(app_module._airframe_ids_for_keys(keys, include_partial=False)) == 2

    def test_a_type_with_only_partial_airframes_counts_zero(self, client, db_session, make_aircraft):
        t = _type(db_session, "XB-70", slug="xb-70", number_built=2)
        make_aircraft(manufacturer="North American", model="XB-70", completeness="wreckage")
        import app as app_module
        assert app_module._type_airframe_counts().get(t.id, 0) == 0
        body = client.get("/types/xb-70").get_data(as_text=True)
        assert 'built, <span class="num">0</span> are in the register' in body
        assert 'id="partial-note"' in body


class TestDisplay:
    def test_aircraft_page_says_so(self, client, concordes):
        nose = concordes[2]
        body = client.get(f"/aircraft/{nose.id}").get_data(as_text=True)
        assert 'id="partial-airframe-note"' in body
        assert 'id="airframe-extent">Cockpit / nose section' in body

    def test_complete_aircraft_page_says_nothing(self, client, concordes):
        whole = concordes[1][0]
        body = client.get(f"/aircraft/{whole.id}").get_data(as_text=True)
        assert "partial-airframe-note" not in body and "airframe-extent" not in body

    def test_replica_page_says_replica(self, client, concordes):
        wooden = models.Aircraft.query.filter_by(aircraft_name="Wooden One").one()
        body = client.get(f"/aircraft/{wooden.id}").get_data(as_text=True)
        assert "This is a replica, not an original airframe." in body
        assert 'id="airframe-extent">Replica<' in body

    def test_museum_page_labels_it(self, client, concordes):
        nose = concordes[2]
        museum_id = nose.museum_links.first().museum_id
        body = client.get(f"/museums/{museum_id}").get_data(as_text=True)
        assert "Cockpit / nose section" in body


class TestSearchFilter:
    def _tails(self, client, value):
        r = client.get(f"/api/v1/aircraft/search?q=Concorde&completeness={value}")
        assert r.status_code == 200, r.get_json()
        return r.get_json()

    def test_partial_returns_everything_not_complete(self, client, concordes):
        body = self._tails(client, "partial")
        assert body["total"] == 2
        assert {a["completeness"] for a in body["results"]} == {"cockpit", "section"}

    def test_replica_filter(self, client, concordes):
        get = lambda v: client.get(f"/api/v1/aircraft/search?q=Concorde&replica={v}").get_json()
        assert [a["aircraft_name"] for a in get("true")["results"]] == ["Wooden One"]
        assert get("false")["total"] == 4
        assert client.get("/api/v1/aircraft/search?replica=sort-of").status_code == 400

    def test_the_survivor_query(self, client, concordes):
        body = client.get(
            "/api/v1/aircraft/search?q=Concorde&completeness=complete&replica=false").get_json()
        assert {a["tail_number"] for a in body["results"]} == {"G-BBDG", "F-BVFC"}

    def test_complete_is_about_extent_only(self, client, concordes):
        body = self._tails(client, "complete")
        assert body["total"] == 3, "two airframes and the whole replica"

    def test_exact_value(self, client, concordes):
        assert self._tails(client, "section")["total"] == 1

    def test_unfiltered_search_still_finds_everything(self, client, concordes):
        assert client.get("/api/v1/aircraft/search?q=Concorde").get_json()["total"] == 5

    def test_unknown_value_is_an_error_not_an_empty_list(self, client, concordes):
        assert client.get("/api/v1/aircraft/search?completeness=nose").status_code == 400


class TestMerge:
    def test_a_section_does_not_merge_into_a_whole_airframe(self, admin_client, make_aircraft):
        keep = make_aircraft(manufacturer="BAC", model="Concorde", tail_number="G-BBDG")
        drop = make_aircraft(manufacturer="BAC", model="Concorde", completeness="cockpit")
        r = admin_client.post(f"/api/v1/aircraft/{keep.id}/merge", json={"drop_id": drop.id})
        assert r.status_code >= 400
        assert models.Aircraft.query.count() == 2

    def test_a_replica_does_not_merge_into_the_real_thing(self, admin_client, make_aircraft):
        keep = make_aircraft(manufacturer="BAC", model="Concorde", tail_number="G-BBDG")
        drop = make_aircraft(manufacturer="BAC", model="Concorde", is_replica=True)
        r = admin_client.post(f"/api/v1/aircraft/{keep.id}/merge", json={"drop_id": drop.id})
        assert r.status_code >= 400
        assert models.Aircraft.query.count() == 2


class TestVocabularyStaysInStep:
    """Five places spell the vocabulary out; they must not drift apart."""

    def _read(self, name):
        import os
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, name), encoding="utf-8") as fh:
            return fh.read()

    @pytest.mark.parametrize("name", ["schema.sql", "migrate_airframe_completeness.sql"])
    def test_sql_enum(self, name):
        enum = "ENUM('complete','cockpit','fuselage','section','wreckage')"
        assert enum in self._read(name)
        assert set(enum[5:-1].replace("'", "").split(",")) == models.AIRFRAME_COMPLETENESS_VALUES
        assert "is_replica" in self._read(name)

    @pytest.mark.parametrize("name", ["static/js/app.js", "templates/admin_aircraft.html",
                                      "templates/admin_aircraft_new.html"])
    def test_front_end_labels(self, name):
        text = self._read(name)
        for value, label in models.AIRFRAME_COMPLETENESS_LABELS.items():
            assert value in text and label in text, (name, value)
