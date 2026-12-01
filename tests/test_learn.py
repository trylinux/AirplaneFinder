"""Learn: long-form type histories."""
import pytest

from learn import cited_paragraphs, era_for, strip_cites


# ── fixtures ──

@pytest.fixture
def source(db_session):
    from models import Source
    s = Source(slug="nmusaf", name="National Museum of the USAF", kind="official",
               homepage_url="https://www.nationalmuseum.af.mil/")
    db_session.add(s)
    db_session.commit()
    return s


@pytest.fixture
def make_type(db_session):
    import models

    def _factory(**kwargs):
        d = dict(model="P-51", variant=None, display_name="North American P-51 Mustang",
                 description="Escort fighter.", manufacturer="North American",
                 model_name="Mustang", aircraft_type="fixed_wing", military_civilian="military",
                 manufacturer_scope="", slug="p-51", is_published=True, first_flight_year=1940)
        d.update(kwargs)
        t = models.AircraftType(**d)
        t.sync_key()
        db_session.add(t)
        db_session.commit()
        return t
    return _factory


def payload(**over):
    d = {
        "summary": "The fighter that took the bombers to Berlin [1].",
        "status": "published",
        "sections": [
            {"heading": "Origins", "body": "Designed in 1940 [1].\n\nFor the British Purchasing Commission."},
            {"heading": "Service", "body": "Escorted the heavy bombers."},
            {"heading": "Survivors", "body": "Many still fly."},
        ],
        "citations": [{"source": "nmusaf", "url": "https://www.nationalmuseum.af.mil/p51",
                       "title": "P-51D fact sheet"}],
    }
    d.update(over)
    return d


# ── pure helpers ──

def test_cited_paragraphs_escapes_and_links():
    out = cited_paragraphs("<script>x</script> fact [1].\n\nTwo [2] [9].", 2)
    assert len(out) == 2
    assert "<script>" not in out[0] and "&lt;script&gt;" in out[0]
    assert '<a href="#cite-1"' in out[0]
    assert '<a href="#cite-2"' in out[1]
    assert "[9]" in out[1] and "#cite-9" not in out[1]   # past the list: left as text


def test_markup_inside_a_marker_cannot_escape():
    out = cited_paragraphs('[1]"><img src=x onerror=alert(1)>', 1)[0]
    assert "<img" not in out


def test_strip_cites():
    assert strip_cites("Went to Berlin [1] and back [12].") == "Went to Berlin and back."


@pytest.mark.parametrize("year,era", [(1903, "Pioneers and the First World War"),
                                      (1939, "Second World War"), (1940, "Second World War"),
                                      (1954, "The early jet age"), (1964, "The Cold War"),
                                      (1996, "Since the Cold War"), (None, "Undated")])
def test_era_for(year, era):
    assert era_for(year) == era


# ── write API ──

def test_put_creates_then_replaces(admin_client, make_type, source):
    make_type()
    r = admin_client.put("/api/v1/learn/p-51", json=payload())
    assert r.status_code == 201, r.get_json()
    d = r.get_json()
    assert [s["heading"] for s in d["sections"]] == ["Origins", "Service", "Survivors"]
    assert d["citations"][0]["source"] == "nmusaf"
    r = admin_client.put("/api/v1/learn/p-51", json=payload(
        status="draft", sections=[{"heading": "Only", "body": "One section."}], citations=[],
        summary="Rewritten."))
    assert r.status_code == 200
    d = r.get_json()
    assert d["status"] == "draft" and len(d["sections"]) == 1 and d["citations"] == []


def test_put_requires_readwrite(client, viewer_client, make_type, source):
    make_type()
    assert client.put("/api/v1/learn/p-51", json=payload()).status_code in (401, 403)


def test_put_unknown_type_404(admin_client):
    assert admin_client.put("/api/v1/learn/nope", json=payload(status="draft")).status_code == 404


def test_unpublished_type_accepts_draft_through_uploader_api(
        client, manager_user, make_type, source, db_session):
    from models import ApiKey, TypeHistory

    t = make_type(is_published=False)
    key, token = ApiKey.generate(manager_user.id, permissions="readwrite")
    db_session.add(key)
    db_session.commit()
    headers = {"Authorization": f"Bearer {token}"}
    url = "/api/v1/learn/p-51"

    preview = client.put(url + "?dry_run=true", headers=headers, json=payload(status="draft"))
    assert preview.status_code == 200, preview.get_json()
    assert preview.get_json()["valid"] and not preview.get_json()["exists"]
    assert TypeHistory.query.count() == 0

    saved = client.put(url, headers=headers, json=payload(status="draft"))
    assert saved.status_code == 201, saved.get_json()
    assert saved.get_json()["status"] == "draft"
    assert not t.is_published

    revised = client.put(url, headers=headers, json=payload(status="draft", summary="Revised draft."))
    assert revised.status_code == 200, revised.get_json()
    assert TypeHistory.query.count() == 1

    staff = client.get(url, headers=headers)
    assert staff.get_json()["summary"] == "Revised draft."
    assert staff.cache_control.private and staff.cache_control.no_store
    assert client.get(url).status_code == 404
    assert client.get("/learn/p-51").status_code == 404
    assert "/learn/p-51" not in client.get("/learn?q=Mustang").get_data(as_text=True)
    assert client.get("/api/v1/learn?include_drafts=true&q=Mustang").get_json()["total"] == 0


def test_staff_can_preview_and_edit_history_before_type_publication(
        manager_client, make_type, source, db_session):
    _history(db_session, make_type(is_published=False), source, "draft")
    preview = manager_client.get("/learn/p-51")
    assert preview.status_code == 200 and b"Draft" in preview.data
    assert preview.cache_control.private and preview.cache_control.no_store
    assert manager_client.get("/learn/p-51/edit").status_code == 200


def test_viewer_cannot_read_or_write_history_of_unpublished_type(
        viewer_client, make_type, source, db_session):
    _history(db_session, make_type(is_published=False), source, "draft")
    assert viewer_client.get("/learn/p-51").status_code == 404
    assert viewer_client.get("/learn/p-51/edit").status_code == 404
    assert viewer_client.get("/api/v1/learn/p-51").status_code == 404
    r = viewer_client.put("/api/v1/learn/p-51", json=payload(status="draft"))
    assert r.status_code == 403


def test_publish_history_requires_published_type(
        client, admin_user, make_type, source, db_session):
    from models import ApiKey

    t = make_type(is_published=False)
    h = _history(db_session, t, source, "draft")
    key, token = ApiKey.generate(admin_user.id, permissions="admin")
    db_session.add(key)
    db_session.commit()
    headers = {"Authorization": f"Bearer {token}"}
    url = "/api/v1/learn/p-51"
    for suffix in ("?dry_run=true", ""):
        r = client.put(url + suffix, headers=headers, json=payload(summary="New published history."))
        assert r.status_code == 409, r.get_json()
    assert h.status == "draft" and h.summary != "New published history."

    t.is_published = True
    db_session.commit()
    assert client.get(url).status_code == 404
    r = client.put(url, headers=headers, json=payload(summary="New published history."))
    assert r.status_code == 200, r.get_json()
    assert client.get(url).get_json()["summary"] == "New published history."


@pytest.mark.parametrize("bad,needle", [
    ({"summary": ""}, "summary"),
    ({"status": "live"}, "status"),
    ({"sections": "not a list"}, "sections"),
    ({"sections": [{"heading": 5, "body": "x"}]}, "heading"),
    ({"sections": [{"heading": "A", "body": "  "}]}, "body"),
    ({"sections": [{"heading": "A", "body": "x"}, {"heading": "a", "body": "y"}]}, "twice"),
    ({"summary": "Claim [2]."}, "[2]"),
    ({"citations": []}, "at least one citation"),
    ({"citations": [{"source": "nobody"}]}, "unknown source"),
])
def test_put_validation(admin_client, make_type, source, bad, needle):
    make_type()
    r = admin_client.put("/api/v1/learn/p-51", json=payload(**bad))
    assert r.status_code == 400
    assert needle in " ".join(r.get_json()["errors"])


def test_draft_may_be_unsourced(admin_client, make_type, source):
    make_type()
    r = admin_client.put("/api/v1/learn/p-51", json=payload(
        status="draft", summary="Unsourced draft.", citations=[],
        sections=[{"heading": "Notes", "body": "Work in progress."}]))
    assert r.status_code == 201


def test_delete_is_admin_only(manager_client, make_type, source, db_session):
    from models import TypeHistory, AircraftType
    t = make_type()
    db_session.add(TypeHistory(aircraft_type_id=t.id, summary="x", status="draft"))
    db_session.commit()
    assert manager_client.delete("/api/v1/learn/p-51").status_code == 403


def test_deleting_type_deletes_history(admin_client, make_type, source, db_session):
    from models import TypeHistory
    t = make_type()
    admin_client.put("/api/v1/learn/p-51", json=payload())
    db_session.delete(t)
    db_session.commit()
    assert TypeHistory.query.count() == 0


# ── read side ──

def _history(db_session, t, source, status):
    """Built in the database, not through the API: admin_client and
    manager_client share one test client, so a fixture that logs one in
    and out leaves the other signed out too."""
    from models import TypeHistory, TypeHistorySection, TypeHistoryCitation
    p = payload(status=status)
    h = TypeHistory(aircraft_type_id=t.id, summary=p["summary"], status=status)
    h.sections = [TypeHistorySection(position=i, **sec) for i, sec in enumerate(p["sections"])]
    h.citations = [TypeHistoryCitation(source_id=source.id, url=p["citations"][0]["url"],
                                       title=p["citations"][0]["title"], position=0,
                                       citation_key="k1")]
    db_session.add(h)
    db_session.commit()
    return h


@pytest.fixture
def published(db_session, make_type, source):
    return _history(db_session, make_type(), source, "published")


@pytest.fixture
def drafted(db_session, make_type, source):
    return _history(db_session, make_type(), source, "draft")


def test_public_page_renders_sections_citations_and_specs(client, published, make_aircraft):
    make_aircraft(manufacturer="North American", model="P-51", variant="D", tail_number="44-73029")
    html = client.get("/learn/p-51").get_data(as_text=True)
    assert "took the bombers to Berlin" in html
    assert 'id="origins"' in html and 'href="#origins"' in html
    assert 'href="#cite-1"' in html and 'id="cite-1"' in html
    assert "P-51D fact sheet" in html
    assert "/types/p-51" in html
    assert ">1<" in html            # airframe count


def test_index_groups_by_era(client, published):
    html = client.get("/learn").get_data(as_text=True)
    assert "Second World War" in html and "/learn/p-51" in html
    assert "[1]" not in html        # markers stripped from excerpts


def test_draft_hidden_from_public(client, drafted):
    assert client.get("/learn/p-51").status_code == 404
    assert "/learn/p-51" not in client.get("/learn").get_data(as_text=True)
    assert client.get("/api/v1/learn/p-51").status_code == 404
    assert client.get("/api/v1/learn?include_drafts=true").get_json()["total"] == 0


def test_draft_visible_to_staff(manager_client, drafted):
    r = manager_client.get("/learn/p-51")
    assert r.status_code == 200 and b"Draft" in r.data
    assert manager_client.get("/api/v1/learn?include_drafts=true").get_json()["total"] == 1


def test_staff_index_lists_unwritten_types(manager_client, make_type, make_aircraft):
    make_type(model="F-4", slug="f-4", display_name="McDonnell Douglas F-4 Phantom II",
              manufacturer="McDonnell Douglas", model_name="Phantom II")
    html = manager_client.get("/learn").get_data(as_text=True)
    assert "Not written yet" in html and "/learn/f-4/edit" in html


def test_public_index_has_no_worklist(client, make_type):
    make_type()
    assert "Not written yet" not in client.get("/learn").get_data(as_text=True)


def test_api_get_includes_matching_facts(client, published, db_session):
    from models import AircraftFact
    db_session.add(AircraftFact(fact="Merlin-engined.", designations="P-51"))
    db_session.add(AircraftFact(fact="Unrelated.", designations="F-4"))
    db_session.commit()
    d = client.get("/api/v1/learn/p-51").get_json()
    assert [f["fact"] for f in d["facts"]] == ["Merlin-engined."]
    assert "Merlin-engined." in client.get("/learn/p-51").get_data(as_text=True)


def test_type_and_airframe_pages_link_to_history(client, published, make_aircraft):
    a = make_aircraft(manufacturer="North American", model="P-51", variant="D", tail_number="44-73029")
    assert "/learn/p-51" in client.get("/types/p-51").get_data(as_text=True)
    assert "/learn/p-51" in client.get(f"/aircraft/{a.id}").get_data(as_text=True)


def test_no_history_link_while_draft(client, drafted):
    assert "/learn/p-51" not in client.get("/types/p-51").get_data(as_text=True)


def test_nav_has_learn(client):
    assert 'href="/learn"' in client.get("/").get_data(as_text=True)


def test_pages_render_before_migration(client, db_session, make_type, make_aircraft):
    """Deploy happens on merge, migrate_type_histories.sql by hand: until
    it runs, the type and airframe pages must still render."""
    from sqlalchemy import text
    make_type()
    a = make_aircraft(manufacturer="North American", model="P-51", variant="D", tail_number="44-73029")
    for t in ("type_history_citations", "type_history_sections", "type_histories"):
        db_session.execute(text(f"DROP TABLE {t}"))
    db_session.commit()
    db_session.expire_all()
    assert client.get("/types/p-51").status_code == 200
    assert client.get(f"/aircraft/{a.id}").status_code == 200


def test_dry_run_validates_without_saving(admin_client, make_type, source):
    from models import TypeHistory
    make_type()
    r = admin_client.put("/api/v1/learn/p-51?dry_run=true", json=payload())
    assert r.status_code == 200 and r.get_json()["valid"] is True
    assert r.get_json()["citations"] == 1
    assert TypeHistory.query.count() == 0
    assert admin_client.put("/api/v1/learn/p-51?dry_run=true",
                            json=payload(summary="")).status_code == 400


# ── short profiles: opening + untitled body ──

SHORT = {
    "summary": "In 1940 North American promised the British a fighter in 120 days [1].",
    "status": "published",
    "sections": [{"heading": "", "body": "It flew as the NA-73X in October that year."}],
    "citations": [{"source": "nmusaf", "url": "https://www.nationalmuseum.af.mil/p51"}],
}


def test_short_profile_saves_and_renders_without_headings(admin_client, client, make_type, source):
    make_type()
    r = admin_client.put("/api/v1/learn/p-51", json=SHORT)
    assert r.status_code == 201, r.get_json()
    assert r.get_json()["sections"][0]["heading"] == ""
    admin_client.get("/logout")
    html = client.get("/learn/p-51").get_data(as_text=True)
    assert "It flew as the NA-73X" in html
    assert 'class="learn-toc"' not in html
    assert "<h2></h2>" not in html


def test_opening_only_is_valid(admin_client, make_type, source):
    make_type()
    r = admin_client.put("/api/v1/learn/p-51", json={**SHORT, "sections": []})
    assert r.status_code == 201


def test_two_untitled_sections_are_not_duplicate_headings(admin_client, make_type, source):
    make_type()
    body = {**SHORT, "sections": [{"heading": "", "body": "One."}, {"body": "Two."}]}
    assert admin_client.put("/api/v1/learn/p-51", json=body).status_code == 201


# ── editor ──

def test_editor_requires_sign_in(client, make_type):
    make_type()
    r = client.get("/learn/p-51/edit")
    assert r.status_code in (302, 401)


def test_editor_for_staff_loads_existing_profile(manager_client, published):
    html = manager_client.get("/learn/p-51/edit").get_data(as_text=True)
    assert 'id="le-save"' in html and 'id="le-publish"' in html
    assert "took the bombers to Berlin" in html          # embedded JSON
    assert "<fieldset disabled" not in html


def test_editor_works_for_a_type_with_no_profile_yet(manager_client, make_type):
    make_type()
    r = manager_client.get("/learn/p-51/edit")
    assert r.status_code == 200 and b">New<" in r.data


def test_editor_read_only_for_viewer(viewer_client, published):
    html = viewer_client.get("/learn/p-51/edit").get_data(as_text=True)
    assert "<fieldset disabled" in html and 'id="le-save"' not in html


def test_viewer_cannot_open_a_draft_in_the_editor(viewer_client, drafted):
    assert viewer_client.get("/learn/p-51/edit").status_code == 404


def test_viewer_cannot_save(viewer_client, make_type, source):
    make_type()
    assert viewer_client.put("/api/v1/learn/p-51", json=payload()).status_code in (401, 403)


def test_embedded_json_cannot_break_out_of_script(manager_client, make_type, source, db_session):
    from models import TypeHistory
    t = make_type()
    db_session.add(TypeHistory(aircraft_type_id=t.id, status="draft",
                               summary="</script><script>alert(1)</script>"))
    db_session.commit()
    html = manager_client.get("/learn/p-51/edit").get_data(as_text=True)
    assert "</script><script>alert(1)" not in html


# client and manager_client share one test client, so each role gets its own test.
def test_edit_link_hidden_from_public(client, published):
    assert "/learn/p-51/edit" not in client.get("/learn/p-51").get_data(as_text=True)


def test_edit_link_shown_to_staff(manager_client, published):
    assert "/learn/p-51/edit" in manager_client.get("/learn/p-51").get_data(as_text=True)


def test_type_page_offers_write_link_to_staff_when_no_profile(manager_client, make_type):
    make_type()
    assert "/learn/p-51/edit" in manager_client.get("/types/p-51").get_data(as_text=True)


def test_sources_search(client, source, db_session):
    from models import Source
    db_session.add(Source(slug="wikipedia", name="Wikipedia", kind="reference"))
    db_session.commit()
    d = client.get("/api/v1/sources?q=wiki").get_json()
    assert [s["slug"] for s in d["results"]] == ["wikipedia"]
    assert client.get("/api/v1/sources").get_json()["total"] == 2   # unfiltered unchanged


def test_excerpt_cuts_cleanly():
    from learn import excerpt
    text = "Lockheed kept building it until 1959, by which time 5,691 had left the line [1]. More text follows here."
    out = excerpt(text, 78)
    assert out.endswith("line…") and "[1]" not in out
    assert excerpt("Short [1].", 50) == "Short."


def test_batch_profiles_are_valid(admin_client, db_session):
    """Every profile file in data/learn passes the server validator as a
    PUBLISHED history: sources exist, every [n] has an entry, two paragraphs."""
    import glob, json, os, re
    from models import AircraftType, Source
    # Every slug the profiles cite. A profile citing anything else fails
    # here, as it would on the live server (unknown source).
    slugs = {s: "other" for s in (
        "museum-20", "museum-26", "naval-history-heritage", "ref-smithsonian", "museum-33",
        "museum-34", "museum-1807", "museum-1987", "museum-36", "museum-101", "museum-4032",
        "museum-32", "museum-38", "museum-35", "museum-3170", "ref-nasa",
        "ref-air-and-space-forces-magazine", "wikipedia")}
    for s, k in slugs.items():
        db_session.add(Source(slug=s, name=s, kind=k))
    files = [f for f in glob.glob("data/learn/*.json") if not f.endswith("TEMPLATE.json")]
    assert files
    for f in files:
        slug = os.path.basename(f)[:-5]
        t = AircraftType(model=slug.upper(), display_name=slug, description="x", aircraft_type="fixed_wing",
                         military_civilian="military", manufacturer_scope="", slug=slug, is_published=True)
        t.sync_key()
        db_session.add(t)
    db_session.commit()
    for f in files:
        slug = os.path.basename(f)[:-5]
        body = {k: v for k, v in json.load(open(f)).items() if not k.startswith("_")}
        paras = [p for p in ([body["summary"]] + [s["body"] for s in body["sections"]]) for p in p.split("\n\n") if p.strip()]
        assert len(paras) == 2, f"{slug}: {len(paras)} paragraphs"
        r = admin_client.put(f"/api/v1/learn/{slug}?dry_run=true", json={**body, "status": "published"})
        assert r.status_code == 200, (slug, r.get_json())


# ── Wikipedia link ──

def test_wikipedia_link_shown_when_not_cited(client, db_session, make_type, source):
    from models import TypeHistory, TypeHistorySection, TypeHistoryCitation
    t = make_type(wikipedia_url="https://en.wikipedia.org/wiki/North_American_P-51_Mustang")
    h = TypeHistory(aircraft_type_id=t.id, summary="Opening [1].", status="published")
    h.sections = [TypeHistorySection(position=0, heading="", body="Body.")]
    h.citations = [TypeHistoryCitation(source_id=source.id, url="https://www.nationalmuseum.af.mil/p51",
                                       position=0, citation_key="a")]
    db_session.add(h); db_session.commit()
    html = client.get("/learn/p-51").get_data(as_text=True)
    assert 'href="https://en.wikipedia.org/wiki/North_American_P-51_Mustang"' in html
    assert "North American P-51 Mustang</a> on Wikipedia" in html


def test_wikipedia_link_not_repeated_when_already_a_source(client, db_session, make_type, source):
    from models import Source, TypeHistory, TypeHistorySection, TypeHistoryCitation
    wp = Source(slug="wikipedia", name="Wikipedia", kind="reference")
    db_session.add(wp); db_session.flush()
    t = make_type(wikipedia_url="https://en.wikipedia.org/wiki/North_American_P-51_Mustang")
    h = TypeHistory(aircraft_type_id=t.id, summary="Opening [1].", status="published")
    h.sections = [TypeHistorySection(position=0, heading="", body="Body.")]
    # same article, written with www. and a trailing slash: still the same page
    h.citations = [TypeHistoryCitation(source_id=wp.id, url="https://www.en.wikipedia.org/wiki/North_American_P-51_Mustang/",
                                       position=0, citation_key="a")]
    db_session.add(h); db_session.commit()
    html = client.get("/learn/p-51").get_data(as_text=True)
    assert "Further reading" not in html
    assert html.count("North_American_P-51_Mustang") == 1


def test_wikipedia_link_ignores_non_http_urls():
    from types import SimpleNamespace
    from learn import wikipedia_link
    assert wikipedia_link(SimpleNamespace(wikipedia_url="javascript:alert(1)"), []) is None
    assert wikipedia_link(SimpleNamespace(wikipedia_url=None), []) is None
