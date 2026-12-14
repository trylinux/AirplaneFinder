"""Museum events: payload validation, upsert and the museum-page view.

Kept out of app.py so the rules (what a valid event looks like, which date
is "next") are testable without a request context. The routes in app.py
are thin wrappers around validate_event_payload / apply_event /
events_for_museum.
"""

from __future__ import annotations

import re
from datetime import date

from models import (
    db, Museum, MuseumEvent, MuseumEventHost, MuseumEventDate,
    EVENT_CATEGORY_VALUES, EVENT_STATUS_VALUES, EVENT_ROLE_VALUES,
)
from validators import http_url_error

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_TEXT_LIMITS = {"name": 200, "type_label": 80, "frequency": 120, "website": 500}
_DATE_TEXT_LIMIT = 160
_MAX_HOSTS = 10
_MAX_DATES = 20
_KEYS = {"slug", "name", "category", "type_label", "status", "frequency", "website",
         "description", "hosts", "dates"}
_DATE_KEYS = {"year", "start_date", "end_date", "date_text", "note", "tentative", "cancelled"}


def _opt_text(data, key, limit):
    v = data.get(key)
    if v is None:
        return None, None
    if not isinstance(v, str):
        return None, f"{key} must be text."
    v = v.strip()
    if len(v) > limit:
        return None, f"{key} is longer than {limit} characters."
    return v or None, None


def _parse_day(value, label):
    if value in (None, ""):
        return None, None
    if not isinstance(value, str):
        return None, f"{label} must be an ISO date (YYYY-MM-DD)."
    try:
        return date.fromisoformat(value), None
    except ValueError:
        return None, f"{label} must be an ISO date (YYYY-MM-DD)."


def _validate_date(raw, i):
    if not isinstance(raw, dict):
        return None, f"dates[{i}] must be an object."
    extra = set(raw) - _DATE_KEYS
    if extra:
        return None, f"dates[{i}] has unknown keys: {', '.join(sorted(extra))}."
    start, err = _parse_day(raw.get("start_date"), f"dates[{i}].start_date")
    if err:
        return None, err
    end, err = _parse_day(raw.get("end_date"), f"dates[{i}].end_date")
    if err:
        return None, err
    if end and not start:
        return None, f"dates[{i}] has an end_date without a start_date."
    end = end or start
    if start and end < start:
        return None, f"dates[{i}] ends before it starts."
    if start and (end - start).days > 200:
        return None, f"dates[{i}] spans more than 200 days."
    year = raw.get("year", start.year if start else None)
    if not isinstance(year, int) or isinstance(year, bool) or not 1900 <= year <= 2100:
        return None, f"dates[{i}].year must be a year between 1900 and 2100."
    if start and start.year != year:
        return None, f"dates[{i}] starts in {start.year} but is filed under {year}."
    text, err = _opt_text(raw, "date_text", _DATE_TEXT_LIMIT)
    if err:
        return None, f"dates[{i}].{err}"
    note, err = _opt_text(raw, "note", _DATE_TEXT_LIMIT)
    if err:
        return None, f"dates[{i}].{err}"
    if not start and not text:
        return None, f"dates[{i}] needs a start_date or a date_text."
    flags = {}
    for k in ("tentative", "cancelled"):
        v = raw.get(k, False)
        if not isinstance(v, bool):
            return None, f"dates[{i}].{k} must be true or false."
        flags[k] = v
    return {"year": year, "start_date": start, "end_date": end if start else None,
            "date_text": text, "note": note, **flags}, None


def validate_event_payload(data, slug):
    """Return (clean_dict, None) or (None, error message)."""
    if not isinstance(data, dict):
        return None, "Body must be a JSON object."
    extra = set(data) - _KEYS
    if extra:
        return None, f"Unknown keys: {', '.join(sorted(extra))}."
    if not SLUG_RE.match(slug or "") or len(slug) > 80:
        return None, "slug must be lower-case words joined by hyphens, at most 80 characters."
    if data.get("slug") not in (None, slug):
        return None, "slug in the body does not match the URL."
    clean = {"slug": slug}
    for key, limit in _TEXT_LIMITS.items():
        clean[key], err = _opt_text(data, key, limit)
        if err:
            return None, err
    if not clean["name"]:
        return None, "name is required."
    err = http_url_error(clean["website"], "website")
    if err:
        return None, err
    desc = data.get("description")
    if desc is not None and not isinstance(desc, str):
        return None, "description must be text."
    clean["description"] = (desc or "").strip() or None
    clean["category"] = data.get("category") or "airshow"
    if clean["category"] not in EVENT_CATEGORY_VALUES:
        return None, f"category must be one of: {', '.join(sorted(EVENT_CATEGORY_VALUES))}."
    clean["status"] = data.get("status") or "active"
    if clean["status"] not in EVENT_STATUS_VALUES:
        return None, f"status must be one of: {', '.join(sorted(EVENT_STATUS_VALUES))}."

    hosts = data.get("hosts")
    if not isinstance(hosts, list) or not hosts:
        return None, "hosts must be a non-empty list: an event belongs to at least one museum."
    if len(hosts) > _MAX_HOSTS:
        return None, f"At most {_MAX_HOSTS} hosts."
    clean_hosts, seen = [], set()
    for i, h in enumerate(hosts):
        if not isinstance(h, dict):
            return None, f"hosts[{i}] must be an object."
        mid, role = h.get("museum_id"), h.get("role", "host")
        if not isinstance(mid, int) or isinstance(mid, bool):
            return None, f"hosts[{i}].museum_id must be an integer."
        if role not in EVENT_ROLE_VALUES:
            return None, f"hosts[{i}].role must be one of: {', '.join(sorted(EVENT_ROLE_VALUES))}."
        if mid in seen:
            return None, f"Museum {mid} is listed twice in hosts."
        seen.add(mid)
        clean_hosts.append({"museum_id": mid, "role": role})
    known = {m.id for m in Museum.query.filter(Museum.id.in_(seen)).all()}
    missing = sorted(seen - known)
    if missing:
        return None, f"Unknown museum id(s): {', '.join(map(str, missing))}."
    clean["hosts"] = clean_hosts

    dates = data.get("dates") or []
    if not isinstance(dates, list) or len(dates) > _MAX_DATES:
        return None, f"dates must be a list of at most {_MAX_DATES} entries."
    clean_dates, years = [], set()
    for i, raw in enumerate(dates):
        d, err = _validate_date(raw, i)
        if err:
            return None, err
        if d["year"] in years:
            return None, f"Two date entries for {d['year']}: one row per year."
        years.add(d["year"])
        clean_dates.append(d)
    clean["dates"] = sorted(clean_dates, key=lambda d: d["year"])
    return clean, None


def apply_event(clean):
    """Create or fully replace the event named by clean['slug'].

    PUT semantics: hosts and dates in the payload are the complete set, so
    a year or a museum left out is removed. Returns (event, created).
    """
    ev = MuseumEvent.query.filter_by(slug=clean["slug"]).first()
    created = ev is None
    if created:
        ev = MuseumEvent(slug=clean["slug"])
        db.session.add(ev)
    for key in ("name", "category", "type_label", "status", "frequency", "website",
                "description"):
        setattr(ev, key, clean[key])

    by_museum = {h.museum_id: h for h in ev.hosts}
    wanted = {h["museum_id"]: h for h in clean["hosts"]}
    for mid, h in list(by_museum.items()):
        if mid not in wanted:
            ev.hosts.remove(h)
    for mid, h in wanted.items():
        if mid in by_museum:
            by_museum[mid].role = h["role"]
        else:
            ev.hosts.append(MuseumEventHost(museum_id=mid, role=h["role"]))

    by_year = {d.year: d for d in ev.dates}
    wanted_years = {d["year"]: d for d in clean["dates"]}
    for yr, d in list(by_year.items()):
        if yr not in wanted_years:
            ev.dates.remove(d)
    for yr, d in wanted_years.items():
        row = by_year.get(yr)
        if row is None:
            row = MuseumEventDate(year=yr)
            ev.dates.append(row)
        for k, v in d.items():
            setattr(row, k, v)
    return ev, created


def _sort_key(item):
    nxt = item["next"]
    status_rank = {"active": 0, "limited": 0, "paused": 2, "discontinued": 3}
    if nxt is not None and nxt.start_date is not None:
        return (status_rank.get(item["event"].status, 1), 0, nxt.start_date.toordinal(),
                item["event"].name)
    if nxt is not None:
        return (status_rank.get(item["event"].status, 1), 1, nxt.year * 10000,
                item["event"].name)
    return (status_rank.get(item["event"].status, 1) + 1, 2, 0, item["event"].name)


def events_for_museum(museum_id, today=None):
    """Events linked to a museum, soonest first, ready for the template.

    Each item: {event, role, role_label, next, last, upcoming}. ``upcoming``
    is true when the next date is real and on the calendar (dated, not
    cancelled) -- the side panel shows only those.
    """
    today = today or date.today()
    hosts = (MuseumEventHost.query
             .filter_by(museum_id=museum_id)
             .join(MuseumEvent)
             .options(db.joinedload(MuseumEventHost.event).selectinload(MuseumEvent.dates),
                      db.joinedload(MuseumEventHost.event).selectinload(MuseumEvent.hosts)
                      .joinedload(MuseumEventHost.museum))
             .all())
    items = []
    for h in hosts:
        ev = h.event
        nxt = ev.next_date(today)
        items.append({
            "event": ev,
            "role": h.role,
            "role_label": h.role_label,
            "next": nxt,
            "last": ev.last_date(today),
            "upcoming": bool(nxt and nxt.start_date and not nxt.cancelled
                             and ev.status in ("active", "limited")),
            "partners": [o.museum for o in ev.hosts if o.museum_id != museum_id and o.museum],
        })
    items.sort(key=_sort_key)
    return items
