"""scripts/apply_corrections.py: delete ordering and requires_delete holds."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "apply_corrections.py"


def load():
    spec = importlib.util.spec_from_file_location("apply_corrections_under_test", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class FakeClient:
    api_key = "k"

    def __init__(self, db):
        self.db = db
        self.calls = []

    def get(self, path):
        aid = int(path.rsplit("/", 1)[1])
        if aid not in self.db:
            raise self.ApiError(404, {"error": "not found"}, path)
        a, mid = self.db[aid]
        return {"aircraft": a, "museums": [{"id": mid, "link_id": aid + 1000}]}

    def patch(self, path, body):
        self.calls.append(("patch", path))

    def delete(self, path):
        self.calls.append(("delete", path))

    def post(self, path, body):
        self.calls.append(("post", path))


@pytest.fixture
def run(tmp_path, monkeypatch):
    mod = load()
    monkeypatch.setattr(mod, "call", lambda fn, *a: fn(*a))
    db = {1: ({"model": "F-4", "tail_number": "63-7417"}, 10),
          2: ({"model": "F-4", "tail_number": None}, 20),
          3: ({"model": "T-33", "tail_number": "X"}, 30)}

    def _run(spec, *flags):
        client = FakeClient(db)
        client.ApiError = mod.ApiError
        monkeypatch.setattr(mod, "AirplaneClient", lambda: client)
        f = tmp_path / "spec.json"
        f.write_text(json.dumps(spec))
        monkeypatch.setattr(sys, "argv", ["x", "--data", str(f), *flags])
        return mod.main(), client.calls
    return _run


SPEC = {"museum_id": None,
        "deletes": [{"id": 1, "expect": ["F-4", "63-7417"], "museum_id": 10, "why": "dup"}],
        "aircraft_patches": [{"id": 2, "expect": ["F-4", None], "museum_id": 20,
                              "set": {"tail_number": "63-7417"}, "requires_delete": 1,
                              "why": "survivor"}]}


def test_delete_runs_before_dependent_patch(run):
    rc, calls = run(SPEC, "--apply", "--delete")
    assert rc == 0
    assert calls == [("delete", "/api/v1/aircraft/1"), ("patch", "/api/v1/aircraft/2")]


def test_dependent_patch_held_without_delete_flag(run, capsys):
    rc, calls = run(SPEC, "--apply")
    assert calls == []
    assert "until aircraft 1 is deleted (needs --delete)" in capsys.readouterr().out


def test_dependent_patch_held_when_delete_guard_fails(run, capsys):
    spec = json.loads(json.dumps(SPEC))
    spec["deletes"][0]["expect"] = ["F-4", "changed"]
    rc, calls = run(spec, "--apply", "--delete")
    assert calls == []
    assert "its delete was skipped" in capsys.readouterr().out


def test_null_museum_id_requires_per_entry_museum(run, capsys):
    spec = json.loads(json.dumps(SPEC))
    del spec["deletes"][0]["museum_id"]
    rc, calls = run(spec)
    assert rc == 2 and calls == []


def test_independent_patch_unaffected(run):
    spec = {"museum_id": 30, "aircraft_patches": [
        {"id": 3, "expect": ["T-33", "X"], "set": {"variant": "A"}, "why": "v"}]}
    rc, calls = run(spec, "--apply")
    assert calls == [("patch", "/api/v1/aircraft/3")]


def test_rerun_after_delete_skips_missing_record(run, capsys):
    """A delete that already happened (404) must not crash the re-run; the
    survivor patch it guards is still planned (its own guard decides)."""
    spec = json.loads(json.dumps(SPEC))
    spec["deletes"][0]["id"] = 99
    spec["aircraft_patches"][0]["requires_delete"] = 99
    rc, calls = run(spec, "--apply", "--delete")
    assert rc == 0
    assert calls == [("patch", "/api/v1/aircraft/2")]
    assert "already deleted - skip" in capsys.readouterr().out


def test_patch_on_missing_record_is_skipped(run, capsys):
    spec = {"museum_id": 30, "aircraft_patches": [
        {"id": 99, "expect": ["T-33", "X"], "set": {"variant": "A"}, "why": "v"}]}
    rc, calls = run(spec, "--apply")
    assert rc == 0 and calls == []
    assert "record no longer exists" in capsys.readouterr().out


def test_other_api_errors_still_raise(run, monkeypatch):
    spec = {"museum_id": 30, "aircraft_patches": [
        {"id": 3, "expect": ["T-33", "X"], "set": {"variant": "A"}, "why": "v"}]}

    def boom(self, path):
        raise self.ApiError(500, {"error": "x"}, path)
    monkeypatch.setattr(FakeClient, "get", boom)
    with pytest.raises(Exception) as ei:
        run(spec, "--apply")
    assert getattr(ei.value, "status", None) == 500
