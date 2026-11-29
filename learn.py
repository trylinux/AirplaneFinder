"""Learn: long-form histories of aircraft types.

A Learn page is the history behind one entry in the type library. The
type's own description is a ~150-word identification card; a TypeHistory
adds a lede, ordered sections and numbered citations. Because it hangs off
the AircraftType record, the page inherits what the type library already
resolves -- specs, aliases, licence builders, every airframe on display --
and the facts that match the type's designations.

Routes
  /learn                    index of published histories, grouped by era
  /learn/<slug>             one history (drafts visible to staff only)
  GET    /api/v1/learn      list
  GET    /api/v1/learn/<slug>
  PUT    /api/v1/learn/<slug>   create or replace the whole history
  DELETE /api/v1/learn/<slug>   admin

Text is plain: paragraphs separated by blank lines, "[3]" cites the third
citation. The cited_paragraphs filter escapes everything before turning
markers into links, so stored text can never inject markup.
"""
import re

from flask import abort, jsonify, render_template, request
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


def cited_paragraphs(text, citation_count):
    """Body text -> list of safe Markup paragraphs with [n] linked.

    A marker past the end of the citation list is left as plain text
    rather than linked to nothing; validation stops one being saved, this
    only protects the page if a citation is later removed by hand.
    """
    out = []
    for para in re.split(r"\n\s*\n", (text or "").strip()):
        para = para.strip()
        if not para:
            continue
        safe = str(escape(para))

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
    url = (getattr(t, "wikipedia_url", None) or "").strip()
    if not url.lower().startswith(("https://", "http://")):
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


def register_learn(app, api_auth_required, get_user, increment_contribution, caller_is_staff,
                   type_airframe_ids, facts_dicts):

    app.add_template_global(published_history, "published_history")
    app.add_template_filter(cited_paragraphs, "cited_paragraphs")
    app.add_template_filter(strip_cites, "strip_cites")
    app.add_template_filter(excerpt, "excerpt")

    def _type_or_404(slug):
        return AircraftType.query.filter_by(slug=slug, is_published=True).first_or_404()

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
        return render_template("learn.html", eras=eras, counts=counts, todo=todo,
                               total=sum(1 for h in histories if h.is_published))

    @app.route("/learn/<slug>")
    def learn_detail(slug):
        t = _type_or_404(slug)
        h = t.history
        if h is None or (not h.is_published and not caller_is_staff()):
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
        return render_template(
            "learn_detail.html", t=t, h=h, anchors=anchors,
            wiki=wikipedia_link(t, h.citations),
            airframe_count=airframe_count, facts=_facts_for_type(t),
            record_sources=list(h.citations), batch_sources=[],
        )

    @app.route("/learn/<slug>/edit")
    @login_required
    def learn_edit(slug):
        """The profile editor. Any signed-in user can open it; saving goes
        through PUT /api/v1/learn/<slug>, which needs edit rights (manager
        and up), so the page is read-only for everyone else."""
        t = _type_or_404(slug)
        h = t.history
        can_edit = bool(current_user.is_manager)
        if h is not None and not h.is_published and not can_edit:
            abort(404)     # drafts stay invisible to accounts that cannot edit them
        return render_template("learn_edit.html", t=t, h=h, can_edit=can_edit,
                               airframe_count=len(type_airframe_ids([t]).get(t.id, [])))

    # ── API ──

    @app.route("/api/v1/learn")
    def api_learn_list():
        include = (request.args.get("include_drafts", "").lower() in ("1", "true", "yes")
                   and caller_is_staff())
        rows = [h.to_dict(full=False) for h in _visible_histories(include)]
        rows.sort(key=lambda d: d["designation"] or "")
        return jsonify({"results": rows, "total": len(rows)})

    @app.route("/api/v1/learn/<slug>")
    def api_learn_get(slug):
        t = _type_or_404(slug)
        h = t.history
        if h is None or (not h.is_published and not caller_is_staff()):
            return jsonify({"error": f"No history for '{slug}'."}), 404
        d = h.to_dict()
        d["facts"] = facts_dicts(_facts_for_type(t))
        return jsonify(d)

    @app.route("/api/v1/learn/<slug>", methods=["PUT"])
    @api_auth_required("readwrite")
    def api_learn_put(slug):
        """Create or replace a type's whole history.

        PUT, not PATCH: a history is edited as one document, and replacing
        sections and citations together is what keeps the [n] markers and
        the citation list numbered consistently.
        """
        t = _type_or_404(slug)
        clean, errors = validate_history(request.get_json(silent=True), cite.SourceResolver())
        if errors:
            return jsonify({"error": errors[0], "errors": errors}), 400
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
