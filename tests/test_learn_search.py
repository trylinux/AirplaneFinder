"""Learn: search, and links between profiles and the rest of the site."""
import pytest

from learn import MentionLinker, cited_paragraphs, mention_terms
from tests.test_learn import make_type, source  # noqa: F401  (fixtures)


def _profile(db_session, t, source, summary, body="", status="published"):
    from models import TypeHistory, TypeHistorySection, TypeHistoryCitation
    h = TypeHistory(aircraft_type_id=t.id, summary=summary, status=status)
    h.sections = [TypeHistorySection(position=0, heading="", body=body)] if body else []
    h.citations = [TypeHistoryCitation(source_id=source.id, url="https://example.org/" + t.slug,
                                       title=t.display_name, position=0, citation_key="k1")]
    db_session.add(h)
    db_session.commit()
    return h


@pytest.fixture
def library(db_session, make_type, source):
    """Four published profiles that mention each other, and one draft."""
    b29 = make_type(model="B-29", slug="b-29", display_name="Boeing B-29 Superfortress",
                    manufacturer="Boeing", model_name="Superfortress", first_flight_year=1942,
                    role_type="bomber")
    spit = make_type(model="Spitfire", slug="spitfire", display_name="Supermarine Spitfire",
                     manufacturer="Supermarine", model_name=None, first_flight_year=1936,
                     role_type="fighter")
    hurr = make_type(model="Hurricane", slug="hurricane", display_name="Hawker Hurricane",
                     manufacturer="Hawker", model_name=None, first_flight_year=1935,
                     role_type="fighter")
    fw = make_type(model="Fw 190", slug="fw-190", display_name="Focke-Wulf Fw 190",
                   manufacturer="Focke-Wulf", model_name="Würger", first_flight_year=1939,
                   role_type="fighter")
    draft = make_type(model="Me 262", slug="me-262", display_name="Messerschmitt Me 262",
                      manufacturer="Messerschmitt", model_name="Schwalbe", first_flight_year=1941)
    _profile(db_session, b29, source,
             "Planned as the successor to the B-17 [1]. B-29s bombed Japan from 1944 [1].",
             "They went to war again over Korea [1].")
    _profile(db_session, spit, source,
             "With the Hawker Hurricane it fought the Battle of Britain [1].",
             "A Hurricane on its own is not linked twice. Later Spitfires met the Fw 190A [1].")
    _profile(db_session, hurr, source,
             "Escorts were left to the faster Spitfires [1].")
    _profile(db_session, fw, source, "Kurt Tank compared the Bf 109 and the Spitfire [1].")
    _profile(db_session, draft, source, "The first jet fighter in service; it met B-29s? No [1].",
             status="draft")
    return {"b29": b29, "spit": spit, "hurr": hurr, "fw": fw, "draft": draft}


# ── search ──

def test_search_page_finds_names_ignoring_spacing_and_accents(client, library):
    html = client.get("/learn?q=super+fortress").get_data(as_text=True)
    assert "/learn/b-29" in html and "1 history for" in html
    assert "/learn/fw-190" in client.get("/learn?q=wurger").get_data(as_text=True)
    assert "/learn/fw-190" in client.get("/learn?q=FW190").get_data(as_text=True)


def test_search_matches_prose_with_highlighted_snippet(client, library):
    html = client.get("/learn?q=korea").get_data(as_text=True)
    assert "/learn/b-29" in html and "<mark>Korea</mark>" in html
    assert "/learn/spitfire" not in html


def test_search_ranks_the_named_type_first(client, library):
    d = client.get("/api/v1/learn?q=spitfire").get_json()
    slugs = [r["slug"] for r in d["results"]]
    assert slugs[0] == "spitfire"
    assert set(slugs) == {"spitfire", "hurricane", "fw-190"}


def test_search_needs_every_word(client, library):
    d = client.get("/api/v1/learn?q=battle+britain").get_json()
    assert [r["slug"] for r in d["results"]] == ["spitfire"]
    assert client.get("/api/v1/learn?q=battle+japan").get_json()["total"] == 0


def test_search_api_snippet_is_plain_text(client, library):
    r = client.get("/api/v1/learn?q=korea").get_json()["results"][0]
    assert r["url"] == "/learn/b-29" and "Korea" in r["snippet"]
    assert "<" not in r["snippet"] and "[1]" not in r["snippet"]


def test_search_never_returns_drafts_to_the_public(client, library):
    assert client.get("/api/v1/learn?q=schwalbe").get_json()["total"] == 0
    assert "/learn/me-262" not in client.get("/learn?q=jet").get_data(as_text=True)


def test_search_query_is_escaped(client, library):
    html = client.get("/learn?q=%3Cscript%3Ealert(1)%3C/script%3E").get_data(as_text=True)
    assert "<script>alert(1)" not in html
    assert "&lt;script&gt;" in html and "No history mentions" in html


def test_index_has_a_search_box(client, library):
    assert 'action="/learn"' in client.get("/learn").get_data(as_text=True)


def test_home_page_wires_learn_into_site_search(client):
    html = client.get("/").get_data(as_text=True)
    assert 'id="quick-learn-results"' in html and "/api/v1/learn" in html


# ── mentions ──

def test_profiles_link_mentions_of_other_profiles(client, library):
    html = client.get("/learn/spitfire").get_data(as_text=True)
    assert '<a class="learn-mention" href="/learn/hurricane">Hawker Hurricane</a>' in html
    assert '<a class="learn-mention" href="/learn/fw-190">Fw 190A</a>' in html
    # Linked once, at the first mention; never to itself.
    assert html.count('href="/learn/hurricane"') >= 1
    assert html.count('class="learn-mention" href="/learn/hurricane"') == 1
    assert 'class="learn-mention" href="/learn/spitfire"' not in html


def test_plural_and_variant_suffixes_link(client, library):
    html = client.get("/learn/hurricane").get_data(as_text=True)
    assert '<a class="learn-mention" href="/learn/spitfire">Spitfires</a>' in html


def test_drafts_and_unprofiled_types_are_never_linked(client, library):
    html = client.get("/learn/b-29").get_data(as_text=True)
    assert "learn-mention" not in html     # B-17 has no profile; B-29s is itself


def _types(*specs):
    from types import SimpleNamespace as NS
    return [NS(slug=s, designation=d, model_name=n, manufacturer=m, aliases=[]) for s, d, n, m in specs]


def test_ambiguous_names_and_bare_numbers_do_not_link():
    terms = mention_terms(_types(
        ("a-4", "A-4", "Skyhawk", "Douglas"), ("172", "172", "Skyhawk", "Cessna"),
        ("hunter", "Hunter", None, "Hawker"), ("747", "747", None, "Boeing")))
    lk = MentionLinker(terms)
    out = str(cited_paragraphs("The Skyhawk, a Hunter, 747 crew and a Douglas Skyhawk and A-4E.", 0, lk)[0])
    assert 'href="/learn/a-4">Douglas Skyhawk</a>' in out
    assert "Skyhawk," in out and '>Skyhawk</a>,' not in out      # name alone: two types
    assert '>Hunter</a>' not in out                               # word alone
    assert '/learn/747' not in out                                # bare number
    assert lk.seen == ["a-4"]                                     # A-4E: already linked


def test_designation_inside_another_does_not_link():
    lk = MentionLinker(mention_terms(_types(("c-3", "C-3", None, "X"), ("b-2", "B-2", "Spirit", "Northrop"))))
    out = str(cited_paragraphs("A DC-3 and a B-24 flew past.", 0, lk)[0])
    assert "learn-mention" not in out


def test_mention_linking_cannot_inject_markup():
    lk = MentionLinker(mention_terms(_types(("f-4", "F-4", None, "McDonnell"))))
    out = str(cited_paragraphs('<b>F-4</b> "F-4" [1]', 1, lk)[0])
    assert "<b>" not in out and "&lt;b&gt;" in out
    assert out.count("learn-mention") == 1 and 'href="#cite-1"' in out


# ── related pages ──

def test_profile_sidebar_lists_related_histories(client, library):
    html = client.get("/learn/hurricane").get_data(as_text=True)
    assert "Related histories" in html
    assert 'href="/learn/spitfire"' in html          # mentioned here, and mentions it
    assert "/learn/me-262" not in html               # draft


def test_profile_lists_where_to_see_one(client, library, make_aircraft, make_museum, make_link):
    m = make_museum(name="Imperial War Museum Duxford", city="Duxford", country="United Kingdom")
    gone = make_museum(name="Closed Store", city="Nowhere")
    make_link(make_aircraft(manufacturer="Supermarine", model="Spitfire", variant="Mk IX"), m)
    make_link(make_aircraft(manufacturer="Supermarine", model="Spitfire", variant="Mk XVI"), gone,
              display_status="in_storage")
    html = client.get("/learn/spitfire").get_data(as_text=True)
    assert "Where to see one" in html and f'href="/museums/{m.id}"' in html
    assert f'href="/museums/{gone.id}"' not in html


def test_profile_lists_alternative_designations(client, db_session, library):
    from models import AircraftTypeAlias
    a = AircraftTypeAlias(type_id=library["b29"].id, designation="Washington")
    a.sync_key()
    db_session.add(a)
    db_session.commit()
    html = client.get("/learn/b-29").get_data(as_text=True)
    assert "Also catalogued as" in html and "/aircraft?designation=Washington" in html


def test_museum_page_links_to_histories_of_its_aircraft(client, library, make_aircraft,
                                                        make_museum, make_link):
    m = make_museum(name="Duxford")
    for v in ("Mk I", "Mk IX"):
        make_link(make_aircraft(manufacturer="Supermarine", model="Spitfire", variant=v), m)
    make_link(make_aircraft(manufacturer="Messerschmitt", model="Me 262"), m)   # draft profile
    make_link(make_aircraft(manufacturer="Lockheed", model="C-130"), m)        # no profile
    html = client.get(f"/museums/{m.id}").get_data(as_text=True)
    assert "Learn about what" in html and 'href="/learn/spitfire"' in html and "2 here" in html
    assert "/learn/me-262" not in html and "/learn/c-130" not in html


def test_museum_page_without_profiled_types_has_no_learn_block(client, make_aircraft, make_museum,
                                                               make_link):
    m = make_museum()
    make_link(make_aircraft(), m)
    assert "Learn about what" not in client.get(f"/museums/{m.id}").get_data(as_text=True)


def test_types_index_marks_profiled_types(client, library):
    html = client.get("/types").get_data(as_text=True)
    assert 'class="type-learn" href="/learn/spitfire"' in html
    assert 'href="/learn/me-262"' not in html


def test_fact_link_carries_the_history(client, db_session, library):
    from models import AircraftFact
    db_session.add(AircraftFact(fact="Pressurised.", designations="B-29"))
    db_session.commit()
    link = client.get("/api/v1/facts/random").get_json()["link"]
    assert link["learn_url"] == "/learn/b-29"


def test_pages_render_before_migration(client, db_session, make_type, make_aircraft, make_museum,
                                       make_link):
    """Production deploys on merge and applies migrate_type_histories.sql by
    hand: the museum and types pages must not 500 in between."""
    make_type()
    m = make_museum()
    make_link(make_aircraft(manufacturer="North American", model="P-51"), m)
    from sqlalchemy import text
    for t in ("type_history_citations", "type_history_sections", "type_histories"):
        db_session.execute(text(f"DROP TABLE {t}"))
    db_session.commit()
    db_session.expire_all()
    assert client.get(f"/museums/{m.id}").status_code == 200
    assert client.get("/types").status_code == 200


def test_search_results_page_has_no_empty_index_message(client, library):
    assert "No histories have been published yet" not in \
        client.get("/learn?q=korea").get_data(as_text=True)


def test_wartime_recon_f_numbers_do_not_link_to_postwar_fighters():
    """Pre-1948, an "F-5" was a photo-recon P-38, not a Northrop F-5."""
    terms = mention_terms(_types(("f-5", "F-5", "Tiger II", "Northrop"), ("f-16", "F-16", None, "GD")))
    text = "Italy acquired P-38Ls and F-5s. Later an F-16."
    old = str(cited_paragraphs(text, 0, MentionLinker(terms, context_year=1939))[0])
    assert "/learn/f-5" not in old and "/learn/f-16" in old       # F-16 is not in the range
    new = str(cited_paragraphs(text, 0, MentionLinker(terms, context_year=1959))[0])
    assert "/learn/f-5" in new
