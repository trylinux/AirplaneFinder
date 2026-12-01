"""Validation and write helpers for record citations.

The routes in app.py stay thin: they authenticate, call into here, commit.
Everything that decides whether a citation is acceptable lives in this file
so the single-record PUT and the bulk endpoint cannot drift apart.
"""

from models import (
    db, Source, AircraftCitation, MuseumCitation, TypeHistoryCitation,
    SOURCE_KINDS, CITATION_BASES, SOURCE_DATE_RE, citation_key,
)
from validators import http_url_error

MAX_CITATIONS_PER_RECORD = 40
SLUG_MAX = 80


def _clean(value, limit):
    if value is None:
        return None
    value = str(value).strip()
    if not value:
        return None
    return value[:limit]


def validate_source(data, partial=False):
    """Return (clean, errors) for a Source payload."""
    errors, clean = [], {}
    for field, limit in (("slug", SLUG_MAX), ("name", 200), ("publisher", 200),
                         ("homepage_url", 500), ("kind", 20), ("notes", 20000)):
        if field in data:
            clean[field] = _clean(data[field], limit)
    if not partial:
        for req in ("slug", "name"):
            if not clean.get(req):
                errors.append(f"{req} is required.")
    slug = clean.get("slug")
    if slug and not all(c.isalnum() or c in "-_." for c in slug):
        errors.append("slug may contain only letters, digits, '-', '_' and '.'.")
    if slug and slug.isdigit():
        errors.append("slug cannot be all digits (it would read as a source id).")
    if clean.get("slug"):
        clean["slug"] = clean["slug"].lower()
    if "kind" in clean:
        clean["kind"] = clean["kind"] or "other"
        if clean["kind"] not in SOURCE_KINDS:
            errors.append(f"kind must be one of {', '.join(SOURCE_KINDS)}.")
    if clean.get("homepage_url"):
        err = http_url_error(clean["homepage_url"], "homepage_url")
        if err:
            errors.append(err)
    return clean, errors


class SourceResolver:
    """Look sources up by slug or id once per request, not once per citation."""

    def __init__(self):
        self._by_slug, self._by_id = {}, {}

    def get(self, ref):
        if type(ref) is int or (isinstance(ref, str) and ref.isdecimal()):
            try:
                sid = int(ref)
            except ValueError:
                return None
            if not 0 < sid <= 2_147_483_647:
                return None
            if sid not in self._by_id:
                self._by_id[sid] = db.session.get(Source, sid)
            return self._by_id[sid]
        if not isinstance(ref, str):
            return None
        slug = ref.strip().lower()
        if not slug:
            return None
        if slug not in self._by_slug:
            self._by_slug[slug] = Source.query.filter_by(slug=slug).first()
        return self._by_slug[slug]


def validate_citations(items, resolver):
    """Validate a list of citation payloads.

    Returns (rows, errors). Each row is a dict ready to become a citation.
    Duplicates within the list collapse to the first occurrence rather than
    erroring, because two research passes citing the same page is normal.
    """
    errors, rows, seen = [], [], set()
    if not isinstance(items, list):
        return [], ["citations must be a list."]
    if len(items) > MAX_CITATIONS_PER_RECORD:
        return [], [f"At most {MAX_CITATIONS_PER_RECORD} citations per record."]
    for i, item in enumerate(items):
        where = f"citation {i}"
        if not isinstance(item, dict):
            errors.append(f"{where}: must be an object.")
            continue
        ref = item.get("source", item.get("source_id"))
        src = resolver.get(ref)
        if src is None:
            errors.append(f"{where}: unknown source {ref!r}.")
            continue
        url = _clean(item.get("url"), 1000)
        if url:
            err = http_url_error(url, f"{where} url")
            if err:
                errors.append(err)
                continue
        title = _clean(item.get("title"), 300)
        date = _clean(item.get("source_date"), 10)
        if date and not SOURCE_DATE_RE.match(date):
            errors.append(f"{where}: source_date must be YYYY, YYYY-MM or YYYY-MM-DD.")
            continue
        basis = (_clean(item.get("basis"), 10) or "record").lower()
        if basis not in CITATION_BASES:
            errors.append(f"{where}: basis must be 'record' or 'batch'.")
            continue
        key = citation_key(src.id, url, title, basis)
        if key in seen:
            continue
        seen.add(key)
        rows.append({"source": src, "url": url, "title": title, "source_date": date,
                     "basis": basis, "position": len(rows), "citation_key": key})
    return rows, errors


_CITATION_TABLES = {
    "aircraft": (AircraftCitation, "aircraft_id"),
    "museums": (MuseumCitation, "museum_id"),
    "type_histories": (TypeHistoryCitation, "history_id"),
}


def replace_citations(record, rows):
    """Make the record's citations exactly ``rows``.

    Existing citations with the same key are updated in place rather than
    deleted and re-inserted, so ids survive a re-run of the applier.
    """
    cls, fk = _CITATION_TABLES[record.__tablename__]
    existing = {c.citation_key: c for c in cls.query.filter_by(**{fk: record.id}).all()}
    keep = set()
    for row in rows:
        cit = existing.get(row["citation_key"])
        if cit is None:
            cit = cls(**{fk: record.id})
            db.session.add(cit)
        cit.source_id = row["source"].id
        cit.source = row["source"]
        for field in ("url", "title", "source_date", "basis", "position", "citation_key"):
            setattr(cit, field, row[field])
        keep.add(row["citation_key"])
    for key, cit in existing.items():
        if key not in keep:
            db.session.delete(cit)
    return len(rows)


def load_citations(record):
    """The record's citations, or [] if the citation tables do not exist yet.

    Production deploys on merge but migrate_sources.sql is applied by hand,
    so for a short window the code can run against a schema without these
    tables. A detail page must still render then, just without sources.
    """
    from sqlalchemy.exc import OperationalError, ProgrammingError
    try:
        return list(record.citations)
    except (OperationalError, ProgrammingError):
        db.session.rollback()
        return []


def split_citations(citations):
    """(record-level, batch-level) for templates."""
    record = [c for c in citations if c.basis == "record"]
    batch = [c for c in citations if c.basis == "batch"]
    return record, batch


def description_paragraphs(text):
    """Paragraphs to render for a stored description.

    Rewritten descriptions are prose separated by blank lines. Records not
    yet rewritten are still semicolon-joined research notes, and those read
    better one note per line -- but splitting PROSE on semicolons breaks
    legitimate sentences, so the note form is only assumed when there is no
    blank line and at least two semicolons.
    """
    text = (text or "").strip()
    if not text:
        return []
    if "\n\n" in text:
        return [p.strip() for p in text.split("\n\n") if p.strip()]
    if text.count(";") >= 2:
        return [p.strip() for p in text.split(";") if p.strip()]
    return [text]
