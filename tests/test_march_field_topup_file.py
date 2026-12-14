"""March Field Air Museum top-up (Dec 2026) must import cleanly.

data/california/march_field_topup_aircraft.csv holds the 18 items on
marchfield.org that were missing from the catalogue. Run it through the real
endpoint against a March Field museum row so a validation failure shows up
here rather than mid-import on production.
"""

import csv
from pathlib import Path

DATA = (Path(__file__).resolve().parent.parent / "data" / "california"
        / "march_field_topup_aircraft.csv")
MUSEUM_CSV = ("name,city,state_province,country,region,latitude,longitude\n"
              "March Field Air Museum,Riverside,California,United States,"
              "North America,33.8803,-117.259\n")


def test_every_row_names_march_field():
    rows = list(csv.DictReader(DATA.open(encoding="utf-8")))
    assert len(rows) == 18
    assert {r["museum_name"] for r in rows} == {"March Field Air Museum"}
    assert all(r["description"].strip() for r in rows)


def test_descriptions_are_unique():
    rows = list(csv.DictReader(DATA.open(encoding="utf-8")))
    assert len({r["description"] for r in rows}) == len(rows)


def test_imports_and_links(admin_client, db_session):
    import models
    r = admin_client.post("/api/v1/museums/bulk_import",
                          json={"format": "csv", "data": MUSEUM_CSV})
    assert r.status_code == 200, r.get_json()
    r = admin_client.post("/api/v1/aircraft/bulk_import",
                          json={"format": "csv",
                                "data": DATA.read_text(encoding="utf-8")})
    assert r.status_code == 200
    report = r.get_json()
    assert report["errors"] == [], report["errors"][:5]
    assert report["created"] == 18
    assert report["linked"] == 18
    museum = models.Museum.query.filter_by(name="March Field Air Museum").one()
    assert models.AircraftMuseum.query.filter_by(museum_id=museum.id).count() == 18
