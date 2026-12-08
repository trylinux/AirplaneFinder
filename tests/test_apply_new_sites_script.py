"""scripts/apply_new_sites.py: create-if-absent museums, guarded relinks."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "apply_new_sites.py"
DATA = ROOT / "data" / "duplicates" / "breckenridge_new_sites_dec2026.json"


def load():
    spec = importlib.util.spec_from_file_location("apply_new_sites_under_test", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Fake:
    api_key = "k"

    def __init__(self, existing=()):
        self.existing = list(existing)
        self.calls = []
        self.next_id = 9000

    def get(self, path, **params):
        if path == "/api/v1/museums/search":
            return {"results": self.existing}
        aid = int(path.rsplit("/", 1)[1])
        return {"aircraft": {"model": "AH-1", "tail_number": "68-15000"},
                "museums": [{"id": 3766, "link_id": 77}]}

    def post(self, path, json=None):
        self.calls.append(("post", path, json))
        if path == "/api/v1/museums":
            self.next_id += 1
            return {"id": self.next_id}
        return {}

    def delete(self, path):
        self.calls.append(("delete", path, None))


SPEC = {"museums": [{"key": "f", "name": "Veterans Memorial Park -- Fosston", "city": "Fosston",
                     "country": "United States", "region": "North America", "why": "w"}],
        "relinks": [{"aircraft_id": 1, "from_museum_id": 3766, "to_museum_key": "f",
                     "expect": ["AH-1", "68-15000"], "why": "w"}]}


@pytest.fixture
def run(tmp_path, monkeypatch):
    mod = load()
    monkeypatch.setattr(mod, "call", lambda fn, *a, **kw: fn(*a, **kw))

    def _run(spec, client, *flags):
        monkeypatch.setattr(mod, "AirplaneClient", lambda: client)
        f = tmp_path / "s.json"
        f.write_text(json.dumps(spec))
        monkeypatch.setattr(sys, "argv", ["x", "--data", str(f), *flags])
        return mod.main()
    return _run


def test_creates_then_links_then_deletes(run):
    c = Fake()
    assert run(SPEC, c, "--apply", "--delete") == 0
    assert [x[:2] for x in c.calls] == [("post", "/api/v1/museums"), ("post", "/api/v1/exhibits"),
                                        ("delete", "/api/v1/exhibits/77")]
    assert c.calls[1][2]["museum_id"] == 9001


def test_existing_museum_is_reused_not_recreated(run):
    c = Fake(existing=[{"id": 55, "name": "Veterans Memorial Park -- Fosston", "city": "Fosston",
                        "country": "United States"}])
    run(SPEC, c, "--apply", "--delete")
    assert ("post", "/api/v1/museums") not in [x[:2] for x in c.calls]
    assert c.calls[0][2]["museum_id"] == 55


def test_old_link_kept_without_delete_flag(run):
    c = Fake()
    run(SPEC, c, "--apply")
    assert ("delete", "/api/v1/exhibits/77") not in [x[:2] for x in c.calls]


def test_guard_blocks_changed_record(run):
    spec = json.loads(json.dumps(SPEC))
    spec["relinks"][0]["expect"] = ["AH-1", "other"]
    c = Fake()
    run(spec, c, "--apply", "--delete")
    assert [x[:2] for x in c.calls] == [("post", "/api/v1/museums")]


def test_dry_run_writes_nothing(run):
    c = Fake()
    run(SPEC, c)
    assert c.calls == []


def test_shipped_file_rows_pass_the_museum_validator():
    from app import _validate_museum_row
    for m in json.loads(DATA.read_text())["museums"]:
        row = {k: (str(v) if v is not None else None) for k, v in m.items() if k not in ("key", "why")}
        clean, errors = _validate_museum_row(row)
        assert not errors, (m["name"], errors)
