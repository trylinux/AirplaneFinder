"""Learn: long-form histories of aircraft types.

A Learn page is the history behind one entry in the type library. The
type's own description is a ~150-word identification card; a TypeHistory
adds a lede, ordered sections and numbered citations. Because it hangs off
the AircraftType record, the page inherits what the type library already
resolves -- specs, aliases, licence builders, every airframe on display --
and the facts that match the type's designations.

Routes
  /learn                    index of published histories, grouped by era;
                            ?q= searches them instead (see search_histories)
  /learn/<slug>             one history (drafts visible to staff only)
  GET    /api/v1/learn      list (?q= ranked search with snippets)
  GET    /api/v1/learn/<slug>
  PUT    /api/v1/learn/<slug>   create or replace the whole history
  DELETE /api/v1/learn/<slug>   admin

Text is plain: paragraphs separated by blank lines, "[3]" cites the third
citation. The cited_paragraphs filter escapes everything before turning
markers into links, so stored text can never inject markup.
"""
import re
import unicodedata

from flask import abort, jsonify, make_response, render_template, request
from flask_login import current_user, login_required
from markupsafe import Markup, escape

import citations as cite
from logger import change_log
from models import (
    db, AircraftFact, AircraftType, TypeHistory, TypeHistorySection,
)

SUMMARY_MAX = 1500
HEADING_MAX = 120
BODY_MAX = 20000
SECTIONS_MAX = 20

_MARKER = re.compile(r"\[(\d{1,2})\]")
# For rendering: also swallow the space before a marker, so "home [1]."
# renders as "home¹." and the marker can never wrap onto a line by itself.
_MARKER_WS = re.compile(r"\s*\[(\d{1,2})\]")

# First-flight year -> era, for grouping the index. Boundaries follow the
# conventional periodisation of aviation history, not round decades: a type
# that first flew in 1939 belongs with the Second World War, not the 1930s.
ERAS = (
    (1918, "Pioneers and the First World War"),
    (1938, "Between the wars"),
    (1945, "Second World War"),
    (1959, "The early jet age"),
    (1989, "The Cold War"),
    (9999, "Since the Cold War"),
)
UNDATED_ERA = "Undated"


def era_for(year):
    if not year:
        return UNDATED_ERA
    for last_year, label in ERAS:
        if year <= last_year:
            return label
    return UNDATED_ERA


def cited_paragraphs(text, citation_count, linker=None):
    """Body text -> list of safe Markup paragraphs with [n] linked.

    A marker past the end of the citation list is left as plain text
    rather than linked to nothing; validation stops one being saved, this
    only protects the page if a citation is later removed by hand.

    `linker` (a MentionLinker) turns mentions of other profiled types into
    links. It runs on the ESCAPED text, before the markers are replaced,
    so it can neither see raw markup nor land inside a citation link.
    """
    out = []
    for para in re.split(r"\n\s*\n", (text or "").strip()):
        para = para.strip()
        if not para:
            continue
        safe = str(escape(para))
        if linker is not None:
            safe = linker.link(safe)

        def link(m):
            n = int(m.group(1))
            if 1 <= n <= citation_count:
                return (f'<sup class="cite-ref"><a href="#cite-{n}" '
                        f'aria-label="Source {n}">{n}</a></sup>')
            return m.group(0)   # unlinked: keep the original spacing

        out.append(Markup(_MARKER_WS.sub(link, safe)))
    return out


def strip_cites(text):
    """Summary text without its [n] markers, for excerpts that carry no sources."""
    return re.sub(r"\s*\[\d{1,2}\]", "", text or "")


def _norm_url(url):
    from urllib.parse import unquote, urlsplit
    p = urlsplit((url or "").strip())
    return (p.netloc.lower().removeprefix("www."), unquote(p.path).rstrip("/"))


def wikipedia_link(t, citations):
    """(url, title) for the type's Wikipedia article, or None when the type
    has none or the profile already cites that exact article (it is then
    in the Sources list, and a second link would just repeat it)."""
    from validation import safe_http_url
    url = safe_http_url(getattr(t, "wikipedia_url", None)) or ""
    if not url:
        return None
    target = _norm_url(url)
    if any(_norm_url(c.url) == target for c in citations if c.url):
        return None
    from urllib.parse import unquote
    title = unquote(url.rstrip("/").rsplit("/", 1)[-1]).replace("_", " ") or "Wikipedia"
    return url, title


def excerpt(text, limit=220):
    """First `limit` characters at a word boundary, citations removed, with
    one clean ellipsis (no "line...." when the cut follows a full stop)."""
    text = " ".join(strip_cites(text).split())
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:.-")
    return cut + "\u2026"



# ── search ──
#
# The Learn collection is small (one history per type, a few hundred words
# each), so search runs in Python over the visible histories rather than
# through a full-text index: that keeps it identical on SQLite (tests) and
# MySQL, and it can do the two things a LIKE cannot -- fold accents, so
# "wurger" finds the Fw 190's Würger, and ignore spacing and punctuation in
# names, so "super fortress" finds the Superfortress and "f4" the F-4.

def _fold(text):
    """Lower-case and strip accents, one output character per input
    character, so a match position in the folded text is the same position
    in the original (the snippet relies on that)."""
    out = []
    for ch in (text or "").lower():
        base = unicodedata.normalize("NFKD", ch)
        out.append(base[0] if base else ch)
    return "".join(out)


def _compact(text):
    return re.sub(r"[^a-z0-9]", "", _fold(text))


def _tokens(q):
    return [t for t in _fold(" ".join((q or "").split())[:100]).split(" ") if t]


def _word_hit(token, folded_text):
    """Token found at the START of a word: "war" finds "warplane", not "toward"."""
    if not token:
        return -1
    m = re.search(r"(?<![a-z0-9])" + re.escape(token), folded_text)
    return m.start() if m else -1


# Field weights: a hit in what the aircraft is CALLED outranks a hit in who
# built it, which outranks a section heading, which outranks a mention in
# the prose. A whole-query match on a name outranks everything.
_W_NAME, _W_MAKER, _W_HEADING, _W_TEXT = 40, 20, 8, 3


def _search_fields(h):
    t = h.aircraft_type
    # Not display_name: it is maker + designation + name, so a search for
    # "Lockheed" would score as a NAME hit on every Lockheed type.
    names = [t.designation, t.model_name] + [a.designation for a in t.aliases]
    if t.model_name and " / " in t.model_name:       # "Skytrain / Dakota"
        names += t.model_name.split(" / ")
    return {
        "names": [n for n in names if n],
        "maker": [m for m in (t.manufacturer, t.also_built_by) if m],
        "headings": [s.heading for s in h.sections if s.heading],
        "text": [strip_cites(h.summary)] + [strip_cites(s.body) for s in h.sections],
    }


def _snippet(paragraphs, tokens, width=240):
    """A window of the prose around the first match, escaped, with every
    matching token wrapped in <mark>. None when the prose has no match."""
    best = None
    flats = [" ".join(p.split()) for p in paragraphs]
    folds = [_fold(f) for f in flats]
    # The whole phrase first, then the longest (most specific) word, each
    # across every paragraph before falling back to the next.
    phrase = " ".join(tokens)
    for tok in [phrase] + sorted(tokens, key=len, reverse=True):
        for flat, folded in zip(flats, folds):
            pos = _word_hit(tok, folded)
            if pos >= 0:
                best = (flat, folded, pos)
                break
        if best:
            break
    if best is None:
        return None
    flat, folded, pos = best
    start = max(0, pos - width // 3)
    if start:
        start = flat.find(" ", start) + 1 or start
    end = min(len(flat), start + width)
    if end < len(flat):
        space = flat.rfind(" ", start, end)
        if space > pos:
            end = space
    piece, fpiece = flat[start:end], folded[start:end]
    # Mark on the folded copy (positions line up with the original).
    spans = []
    for tok in tokens:
        for m in re.finditer(r"(?<![a-z0-9])" + re.escape(tok), fpiece):
            spans.append((m.start(), m.end()))
    spans.sort()
    out, last = [], 0
    for a, b in spans:
        if a < last:
            continue
        out.append(str(escape(piece[last:a])))
        out.append(f"<mark>{escape(piece[a:b])}</mark>")
        last = b
    out.append(str(escape(piece[last:])))
    text = "".join(out).strip()
    return Markup(("…" if start else "") + text + ("…" if end < len(flat) else ""))


def search_histories(histories, q):
    """Rank histories against a query. Returns [(history, score, snippet)].

    Every word of the query has to be found somewhere in the history
    (names, makers, headings or prose), except that a query which, with
    spacing and punctuation ignored, IS one of the type's names always
    matches -- "super fortress" is two words but one name.
    """
    tokens = _tokens(q)
    if not tokens:
        return []
    qc = _compact(q)
    results = []
    for h in histories:
        f = _search_fields(h)
        name_c = [_compact(n) for n in f["names"]]
        score = 0
        whole_name = False
        if qc and qc in name_c:
            score, whole_name = 400, True
        elif len(qc) >= 2 and any(c.startswith(qc) for c in name_c):
            score, whole_name = 200, True
        elif len(qc) >= 3 and any(qc in c for c in name_c):
            score, whole_name = 120, True

        folded = {k: [_fold(v) for v in vals] for k, vals in f.items()}
        all_found = True
        for tok in tokens:
            tc = re.sub(r"[^a-z0-9]", "", tok)
            hit = 0
            if tc and any(tc in c for c in name_c):
                hit = _W_NAME
            elif any(_word_hit(tok, v) >= 0 for v in folded["maker"]):
                hit = _W_MAKER
            elif any(_word_hit(tok, v) >= 0 for v in folded["headings"]):
                hit = _W_HEADING
            elif len(tok) >= 2:
                n = sum(len(re.findall(r"(?<![a-z0-9])" + re.escape(tok), v)) for v in folded["text"])
                hit = _W_TEXT * min(n, 5) if n else 0
            if not hit:
                all_found = False
            score += hit
        if not (all_found or whole_name):
            continue
        if len(tokens) > 1:                        # the words together, in order
            phrase = " ".join(tokens)
            score += 10 * sum(len(re.findall(r"(?<![a-z0-9])" + re.escape(phrase), v))
                              for v in folded["text"] + folded["headings"])
        snippet = _snippet(f["text"], tokens) if not whole_name or score < 400 else None
        results.append((h, score, snippet))
    results.sort(key=lambda r: (-r[1], r[0].aircraft_type.designation or ""))
    return results


# ── mentions: linking one profile to another ──
#
# A history that mentions another profiled type links to it, once, at the
# first mention. What counts as a mention is deliberately conservative,
# because a wrong link is worse than a missing one:
#
#   * a DESIGNATION with both a letter and a digit (B-17, MiG-21, Bf 109,
#     DH.82, Mirage F1), with an optional variant suffix and plural, so
#     "B-17Gs" and "MiG-21bis" link to their type. Bare numbers (47, 737)
#     never link: "47" in prose is far more often a year or a count.
#   * MAKER + NAME ("Hawker Hunter", "English Electric Lightning",
#     "de Havilland Mosquito").
#   * a short list of names that mean only the aircraft (STANDALONE_NAMES).
#
# A name on its own is not enough: "Hunter", "Lightning", "Eagle", "Texan",
# "Spirit", "Dakota", "Mitchell" and "Hercules" all mean other things, and
# Skyhawk and Fitter are each the name of two types in the library. Any
# term that would point at two different profiles is dropped.

STANDALONE_NAMES = frozenset({
    "Spitfire", "Concorde", "Superfortress", "Stratofortress", "Flying Fortress",
    "Starfighter", "Thunderchief", "Blackbird", "Super Sabre", "Fighting Falcon",
    "Tiger Moth", "Sea Harrier", "Jet Provost", "Thunderjet", "Schwalbe",
    "Dragon Lady", "Mirage III", "Sea King", "Shooting Star",
})

_DESIG_SUFFIX = r"(?:[A-Za-z]{1,3}\d{0,2})?s?"


def _is_designation_term(term):
    return bool(term and re.search(r"[A-Za-z]", term) and re.search(r"\d", term)
                and len(term) >= 3)


def _maker_prefixes(manufacturer):
    """'Hawker Siddeley' -> {'Hawker Siddeley', 'Hawker'}; 'de Havilland' stays whole."""
    m = " ".join((manufacturer or "").split())
    if not m:
        return set()
    out = {m}
    first = m.split(" ")[0].split("/")[0]
    if len(first) >= 4 and first[0].isupper():
        out.add(first)
    return out


def mention_terms(types):
    """[(term, slug, kind)] for profiled types; kind is 'desig' or 'name'.
    Terms claimed by two types are dropped."""
    claims = {}
    for t in types:
        desigs = {t.designation} | {a.designation for a in t.aliases}
        for d in desigs:
            if _is_designation_term(d):
                claims.setdefault((d, "desig"), set()).add(t.slug)
        names = set()
        if t.model_name:
            names.update(n.strip() for n in t.model_name.split(" / ") if n.strip())
        if t.designation and not re.search(r"\d", t.designation):
            names.add(t.designation)                # Spitfire, Lancaster, Hunter
        for n in names:
            if len(n) < 3:
                continue
            for maker in _maker_prefixes(t.manufacturer):
                if not n.startswith(maker):
                    claims.setdefault((f"{maker} {n}", "name"), set()).add(t.slug)
            if n in STANDALONE_NAMES:
                claims.setdefault((n, "name"), set()).add(t.slug)
    return [(term, next(iter(slugs)), kind)
            for (term, kind), slugs in claims.items() if len(slugs) == 1]


def _mention_pattern(terms):
    """One alternation, longest term first, over ESCAPED text."""
    if not terms:
        return None
    parts = []
    for term, slug, kind in sorted(terms, key=lambda x: -len(x[0])):
        body = re.escape(str(escape(term))).replace(r"\ ", r"\s+")
        if kind == "desig":
            body += _DESIG_SUFFIX
        else:
            body += "s?"                          # "Spitfires", "Hawker Hunters"
        parts.append(f"(?P<t{len(parts)}>{body})")
    return re.compile(r"(?<![\w.\-/])(?:" + "|".join(parts) + r")(?![\w\-])")


class MentionLinker:
    """Links the first mention of each other profiled type on one page.

    One instance per page render: `seen` carries across the lede and every
    section, so a type mentioned in the lede and again in the body is
    linked once, where the reader meets it first.
    """

    # Before the 1948 redesignation the USAAF's F-1 to F-15 were PHOTO-
    # RECONNAISSANCE conversions (F-5 Lightning, F-6 Mustang, F-13
    # Superfortress), so in a history of a type that first flew before
    # then, "F-5s" is a recon P-38, not a Northrop F-5.
    _PRE_1948_RECON = re.compile(r"^F-(?:[1-9]|1[0-5])$")

    def __init__(self, terms, exclude_slug=None, context_year=None):
        terms = [t for t in terms if t[1] != exclude_slug]
        if context_year and context_year < 1948:
            terms = [t for t in terms if not (t[2] == "desig" and self._PRE_1948_RECON.match(t[0]))]
        self.terms = terms
        self.slugs = [slug for _, slug, _ in sorted(self.terms, key=lambda x: -len(x[0]))]
        self.pattern = _mention_pattern(self.terms)
        self.seen = []      # ordered: the "mentioned here" list for the page

    def link(self, safe_html):
        if self.pattern is None:
            return safe_html

        def repl(m):
            slug = self.slugs[int(m.lastgroup[1:])]
            if slug in self.seen:
                return m.group(0)
            self.seen.append(slug)
            return f'<a class="learn-mention" href="/learn/{slug}">{m.group(0)}</a>'

        return self.pattern.sub(repl, safe_html)

    def mentions(self, text):
        """Slugs mentioned in plain text, without linking anything."""
        if self.pattern is None:
            return set()
        return {self.slugs[int(m.lastgroup[1:])]
                for m in self.pattern.finditer(str(escape(text or "")))}


def history_text(h):
    return "\n\n".join([h.summary or ""] + [s.body or "" for s in h.sections])


def _markers(text):
    return {int(n) for n in _MARKER.findall(text or "")}


def validate_history(data, resolver):
    """Validate a full PUT payload. Returns (clean, errors)."""
    errors = []
    if not isinstance(data, dict):
        return None, ["Body must be a JSON object."]

    summary = data.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        errors.append("summary is required: the opening paragraph.")
        summary = ""
    summary = (summary or "").strip()
    if len(summary) > SUMMARY_MAX:
        errors.append(f"summary is limited to {SUMMARY_MAX} characters.")

    status = data.get("status", "draft")
    if status not in TypeHistory.STATUSES:
        errors.append(f"status must be one of {', '.join(TypeHistory.STATUSES)}.")

    # A short profile is the opening paragraph plus one untitled body
    # section; a longer history adds titled sections. Both are just
    # sections, so zero sections (opening only) is valid too.
    sections = data.get("sections", [])
    clean_sections = []
    if not isinstance(sections, list):
        errors.append("sections must be a list of {heading, body}.")
        sections = []
    elif len(sections) > SECTIONS_MAX:
        errors.append(f"At most {SECTIONS_MAX} sections.")
        sections = []
    seen_headings = set()
    for i, sec in enumerate(sections):
        where = f"section {i + 1}"
        if not isinstance(sec, dict):
            errors.append(f"{where}: must be an object.")
            continue
        heading, body = sec.get("heading", ""), sec.get("body")
        if heading is None:
            heading = ""
        if not isinstance(heading, str):
            errors.append(f"{where}: heading must be text (or empty for an untitled section).")
            continue
        if not isinstance(body, str) or not body.strip():
            errors.append(f"{where}: body is required.")
            continue
        heading = " ".join(heading.split())
        if len(heading) > HEADING_MAX:
            errors.append(f"{where}: heading is limited to {HEADING_MAX} characters.")
        if len(body) > BODY_MAX:
            errors.append(f"{where}: body is limited to {BODY_MAX} characters.")
        if heading and heading.lower() in seen_headings:
            errors.append(f"{where}: heading '{heading}' is used twice.")
        if heading:
            seen_headings.add(heading.lower())
        clean_sections.append({"heading": heading, "body": body.strip(), "position": i})

    rows, cit_errors = cite.validate_citations(data.get("citations", []), resolver)
    errors.extend(cit_errors)

    # Every [n] must point at a citation that exists. Checked against the
    # de-duplicated list, which is what the page numbers.
    used = _markers(summary)
    for sec in clean_sections:
        used |= _markers(sec["body"])
    dangling = sorted(n for n in used if not 1 <= n <= len(rows))
    if dangling and not cit_errors:
        errors.append(f"Citation markers {', '.join(f'[{n}]' for n in dangling)} have no "
                      f"matching entry; there are {len(rows)} citations.")
    # Every catalogue entry carries sources. A draft may be unsourced while
    # it is being written; a published history may not.
    if status == "published" and not rows and not cit_errors:
        errors.append("A published history needs at least one citation.")

    if errors:
        return None, errors
    return {"summary": summary, "status": status, "sections": clean_sections,
            "citations": rows}, []


def published_history(t):
    """The type's history if it is published, else None -- and None, not a
    500, when the type_histories table does not exist yet.

    Production deploys on merge but migrate_type_histories.sql is applied
    by hand, and the type and airframe pages ask for this on every render.
    """
    from sqlalchemy.exc import OperationalError, ProgrammingError
    if t is None:
        return None
    try:
        h = t.history
    except (OperationalError, ProgrammingError):
        db.session.rollback()
        return None
    return h if h is not None and h.is_published else None


def published_history_types():
    """Published types that have a PUBLISHED history -- the set other pages
    link into. [] (not a 500) before migrate_type_histories.sql is applied."""
    from sqlalchemy.exc import OperationalError, ProgrammingError
    try:
        return (AircraftType.query.join(TypeHistory)
                .filter(AircraftType.is_published.is_(True),
                        TypeHistory.status == "published")
                .all())
    except (OperationalError, ProgrammingError):
        db.session.rollback()
        return []


def _maker_key(manufacturer):
    """'Hawker Siddeley' and 'Hawker' are one family of makers for 'related'."""
    m = _fold(manufacturer or "").replace("/", " ").split()
    return m[0] if m and m[0] not in ("de", "the") else " ".join(m[:2])


def related_histories(t, histories, linker, limit=8):
    """Other published profiles worth reading after this one, best first:
    the ones this profile mentions, the ones that mention it, then the same
    maker, then the same era and role. [(history, reason)]."""
    by_slug = {h.aircraft_type.slug: h for h in histories if h.aircraft_type.slug != t.slug}
    own = MentionLinker(mention_terms([t]))
    out, seen = [], set()

    def add(h, reason):
        if h is not None and h.aircraft_type.slug not in seen:
            seen.add(h.aircraft_type.slug)
            out.append((h, reason))

    for slug in linker.seen:
        add(by_slug.get(slug), "Mentioned here")
    for h in by_slug.values():
        if own.mentions(history_text(h)):
            add(h, f"Mentions the {t.designation}")
    era, maker = era_for(t.first_flight_year), _maker_key(t.manufacturer)
    rest = sorted(by_slug.values(), key=lambda h: (abs((h.aircraft_type.first_flight_year or 0)
                                                       - (t.first_flight_year or 0)),
                                                   h.aircraft_type.designation))
    if maker:
        for h in rest:
            if _maker_key(h.aircraft_type.manufacturer) == maker:
                add(h, "Same maker")
    for h in rest:
        o = h.aircraft_type
        if (t.role_type and o.role_type == t.role_type
                and era_for(o.first_flight_year) == era and era != UNDATED_ERA):
            add(h, "Same era and role")
    return out[:limit]


def register_learn(app, api_auth_required, get_user, increment_contribution, caller_is_staff,
                   type_airframe_ids, facts_dicts, museums_for_airframes=None):

    app.add_template_global(published_history, "published_history")
    app.add_template_filter(cited_paragraphs, "cited_paragraphs")
    app.add_template_filter(strip_cites, "strip_cites")
    app.add_template_filter(excerpt, "excerpt")
    app.add_template_global(published_history_types, "published_history_types")

    def _type_or_404(slug, *, include_unpublished=False):
        q = AircraftType.query.filter_by(slug=slug)
        if not include_unpublished:
            q = q.filter_by(is_published=True)
        return q.first_or_404()

    def _private_preview(response):
        response = make_response(response)
        response.headers["Cache-Control"] = "private, no-store"
        return response

    def _type_keys(t):
        keys = {t.match_key}
        keys.update(a.match_key for a in t.aliases)
        keys.discard(None)
        return keys

    def _facts_for_type(t):
        keys = _type_keys(t)
        facts = [f for f in AircraftFact.query.filter(AircraftFact.is_active.is_(True))
                 .order_by(AircraftFact.id.desc())
                 if keys.intersection(f.match_keys())]
        return facts

    def _visible_histories(include_drafts):
        q = (TypeHistory.query.join(AircraftType)
             .filter(AircraftType.is_published.is_(True)))
        if not include_drafts:
            q = q.filter(TypeHistory.status == "published")
        return q.all()

    # ── pages ──

    @app.route("/learn")
    def learn_index():
        staff = caller_is_staff()
        histories = _visible_histories(include_drafts=staff)
        types = [h.aircraft_type for h in histories]
        counts = {tid: len(ids) for tid, ids in type_airframe_ids(types).items()}
        q = " ".join((request.args.get("q") or "").split())[:100]
        if q:
            return render_template("learn.html", q=q, results=search_histories(histories, q),
                                   counts=counts, eras=[], todo=[],
                                   total=sum(1 for h in histories if h.is_published))
        groups = {}
        for h in histories:
            groups.setdefault(era_for(h.aircraft_type.first_flight_year), []).append(h)
        order = [label for _, label in ERAS] + [UNDATED_ERA]
        eras = [(label, sorted(groups[label], key=lambda h: (
                    h.aircraft_type.first_flight_year or 0, h.aircraft_type.designation)))
                for label in order if label in groups]
        # Staff worklist: the published types with no history yet, most
        # airframes first -- where a written history reaches the most pages.
        todo = []
        if staff:
            have = {h.aircraft_type_id for h in histories}
            missing = [t for t in AircraftType.query.filter(AircraftType.is_published.is_(True))
                       if t.id not in have]
            mcounts = {tid: len(ids) for tid, ids in type_airframe_ids(missing).items()}
            todo = sorted(missing, key=lambda t: (-mcounts.get(t.id, 0), t.designation))[:25]
            counts.update(mcounts)
        return render_template("learn.html", q="", results=None, eras=eras, counts=counts,
                               todo=todo, total=sum(1 for h in histories if h.is_published))

    @app.route("/learn/<slug>")
    def learn_detail(slug):
        staff = caller_is_staff()
        t = _type_or_404(slug, include_unpublished=staff)
        h = t.history
        if h is None or (not h.is_published and not staff):
            abort(404)
        airframe_count = len(type_airframe_ids([t]).get(t.id, []))
        # Unique anchors even if two headings slugify alike ("Service" / "Service!").
        anchors, used = {}, set()
        for s in h.sections:
            if not s.heading:
                continue
            a, n = s.anchor, 2
            while a in used:
                a, n = f"{s.anchor}-{n}", n + 1
            used.add(a)
            anchors[s.id] = a
        published = _visible_histories(include_drafts=False)
        # Terms come from PUBLISHED profiles only: a draft is never linked to.
        linker = MentionLinker(mention_terms([p.aircraft_type for p in published]),
                               exclude_slug=t.slug, context_year=t.first_flight_year)
        # Render the prose here, in reading order, so the linker's "first
        # mention" is the first one the reader meets.
        n = len(h.citations)
        lede = cited_paragraphs(h.summary, n, linker)
        bodies = {s.id: cited_paragraphs(s.body, n, linker) for s in h.sections}
        museums = museums_for_airframes(type_airframe_ids([t]).get(t.id, []))[:6] \
            if museums_for_airframes else []
        alt = sorted({a.designation for a in t.aliases} - {t.designation})
        response = render_template(
            "learn_detail.html", t=t, h=h, anchors=anchors, lede=lede, bodies=bodies,
            wiki=wikipedia_link(t, h.citations),
            airframe_count=airframe_count, facts=_facts_for_type(t),
            related=related_histories(t, published, linker), museums=museums,
            alt_designations=alt,
            record_sources=list(h.citations), batch_sources=[],
        )
        return _private_preview(response) if not (t.is_published and h.is_published) else response

    @app.route("/learn/<slug>/edit")
    @login_required
    def learn_edit(slug):
        """The profile editor. Any signed-in user can open it; saving goes
        through PUT /api/v1/learn/<slug>, which needs edit rights (manager
        and up), so the page is read-only for everyone else."""
        can_edit = bool(current_user.is_manager)
        t = _type_or_404(slug, include_unpublished=can_edit)
        h = t.history
        if h is not None and not h.is_published and not can_edit:
            abort(404)     # drafts stay invisible to accounts that cannot edit them
        return _private_preview(render_template(
            "learn_edit.html", t=t, h=h, can_edit=can_edit,
            airframe_count=len(type_airframe_ids([t]).get(t.id, [])),
        ))

    # ── API ──

    @app.route("/api/v1/learn")
    def api_learn_list():
        include = (request.args.get("include_drafts", "").lower() in ("1", "true", "yes")
                   and caller_is_staff())
        histories = _visible_histories(include)
        q = " ".join((request.args.get("q") or "").split())[:100]
        if q:
            rows = []
            for h, score, snip in search_histories(histories, q):
                d = h.to_dict(full=False)
                d.update(score=score, url=f"/learn/{d['slug']}",
                         model_name=h.aircraft_type.model_name,
                         manufacturer=h.aircraft_type.manufacturer,
                         # Plain text: the API never returns markup.
                         snippet=re.sub(r"</?mark>", "", str(snip)) if snip else excerpt(h.summary))
                d["snippet"] = Markup(d["snippet"]).unescape()
                rows.append(d)
            return jsonify({"results": rows, "total": len(rows), "q": q})
        rows = [h.to_dict(full=False) for h in histories]
        rows.sort(key=lambda d: d["designation"] or "")
        return jsonify({"results": rows, "total": len(rows)})

    @app.route("/api/v1/learn/<slug>")
    def api_learn_get(slug):
        staff = caller_is_staff()
        t = _type_or_404(slug, include_unpublished=staff)
        h = t.history
        if h is None or (not h.is_published and not staff):
            return jsonify({"error": f"No history for '{slug}'."}), 404
        d = h.to_dict()
        d["facts"] = facts_dicts(_facts_for_type(t))
        response = jsonify(d)
        return _private_preview(response) if not (t.is_published and h.is_published) else response

    @app.route("/api/v1/learn/<slug>", methods=["PUT"])
    @api_auth_required("readwrite")
    def api_learn_put(slug):
        """Create or replace a type's whole history.

        PUT, not PATCH: a history is edited as one document, and replacing
        sections and citations together is what keeps the [n] markers and
        the citation list numbered consistently.
        """
        # The readwrite decorator already requires a manager-or-higher account.
        t = _type_or_404(slug, include_unpublished=True)
        clean, errors = validate_history(request.get_json(silent=True), cite.SourceResolver())
        if errors:
            return jsonify({"error": errors[0], "errors": errors}), 400
        if not t.is_published and clean["status"] == "published":
            return jsonify({"error": "Publish the aircraft type before publishing its history."}), 409
        if request.args.get("dry_run", "").lower() in ("1", "true", "yes"):
            words = len(clean["summary"].split()) + sum(len(s["body"].split()) for s in clean["sections"])
            return jsonify({"dry_run": True, "valid": True, "exists": t.history is not None,
                            "sections": len(clean["sections"]), "citations": len(clean["citations"]),
                            "word_count": words})
        user = get_user()
        h = t.history
        created = h is None
        if created:
            h = TypeHistory(aircraft_type_id=t.id, created_by=user.id if user else None)
            db.session.add(h)
        h.summary = clean["summary"]
        h.status = clean["status"]
        h.updated_by = user.id if user else None
        h.sections = [TypeHistorySection(**s) for s in clean["sections"]]
        db.session.flush()
        cite.replace_citations(h, clean["citations"])
        increment_contribution()
        db.session.commit()
        db.session.refresh(h)
        change_log.info(f"LEARN_{'CREATE' if created else 'UPDATE'} type={t.slug} "
                        f"status={h.status} by={user.username if user else '?'}")
        return jsonify(h.to_dict()), 201 if created else 200

    @app.route("/api/v1/learn/<slug>", methods=["DELETE"])
    @api_auth_required("admin")
    def api_learn_delete(slug):
        t = _type_or_404(slug)
        if t.history is None:
            return jsonify({"error": f"No history for '{slug}'."}), 404
        db.session.delete(t.history)
        db.session.commit()
        user = get_user()
        change_log.info(f"LEARN_DELETE type={slug} by={user.username if user else '?'}")
        return jsonify({"deleted": True, "slug": slug})
