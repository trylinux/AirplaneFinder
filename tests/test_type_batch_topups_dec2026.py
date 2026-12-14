"""The December 2026 top-up type batch must import cleanly and reach its rows.

A type record that resolves to nothing is invisible on every page, so the
check is end to end: post the batch through the real API, then build each
top-up row's aircraft the way the importer would and resolve it.
"""
import csv
import json
from pathlib import Path

from models import AircraftType, manufacturer_matches, type_match_key

ROOT = Path(__file__).resolve().parent.parent
BATCH = ROOT / "data" / "aircraft_types" / "batch_topups_dec2026.json"
TOPUPS = ROOT / "data" / "topups_dec2026"


def _batch():
    return json.loads(BATCH.read_text(encoding="utf-8"))


def test_batch_keys_are_unique():
    keys = [(type_match_key(r["model"], r.get("variant")), (r.get("manufacturer_scope") or "").strip())
            for r in _batch()]
    assert len(keys) == len(set(keys))


def test_batch_records_are_drafts_with_spec_basis():
    spec = {"length_m", "wingspan_m", "height_m", "max_speed_kmh", "range_km", "ceiling_m"}
    for r in _batch():
        assert r.get("is_published") is False, r["model"]
        if spec & {k for k, v in r.items() if v is not None}:
            assert r.get("spec_basis"), f"{r['model']}: figures without spec_basis"
        assert "\n\n" in r["description"] or len(r["description"]) < 450, r["model"]
        if r.get("wing_type"):
            assert r["aircraft_type"] == "fixed_wing", r["model"]


def test_batch_imports_and_every_new_type_row_resolves(admin_client, make_aircraft):
    batch = _batch()
    rejected = []
    for rec in batch:
        r = admin_client.post("/api/v1/aircraft-types", json=rec)
        if r.status_code != 201:
            rejected.append(f"{rec['model']}: {r.get_data(as_text=True)[:200]}")
    assert not rejected, "the API rejects:\n  " + "\n  ".join(rejected)

    by_key = {}
    for t in batch:
        by_key.setdefault(type_match_key(t["model"], None), []).append(t.get("manufacturer_scope") or "")

    reached, missed = set(), []
    for path in sorted(TOPUPS.glob("*_aircraft.csv")):
        for row in csv.DictReader(open(path, encoding="utf-8")):
            scopes = by_key.get(type_match_key(row["model"], None))
            # A row whose builder no scope admits is correctly left alone: the
            # scope exists so that unrelated aircraft sharing the string
            # (Cassutt III vs Farman III) inherit nothing.
            if scopes is None or not any(not sc or manufacturer_matches(sc, row["manufacturer"])
                                         for sc in scopes):
                continue
            a = make_aircraft(manufacturer=row["manufacturer"], model=row["model"],
                              variant=row["variant"] or None)
            got = AircraftType.resolve_for(a.model, a.variant, a.manufacturer, published_only=False)
            if got is None:
                missed.append(f"{row['manufacturer']} {row['model']} {row['variant']} ({path.name})")
            else:
                reached.add(type_match_key(got.model, None))
    assert not missed, "top-up rows that inherit nothing:\n  " + "\n  ".join(missed)
    unreached = set(by_key) - reached
    assert not unreached, f"type records that reach no top-up row: {sorted(unreached)[:20]}"
