"""scripts/check_type_key_collisions.py: a type must not claim another aircraft."""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))


class _FakeClient:
    def __init__(self, types, aircraft):
        self._types, self._aircraft = types, aircraft

    def get(self, path):
        return self._types

    def iter_aircraft(self):
        return iter(self._aircraft)


def _run(monkeypatch, capsys, types, aircraft):
    mod = importlib.import_module("check_type_key_collisions")
    monkeypatch.setattr(mod, "AirplaneClient", lambda: _FakeClient(types, aircraft))
    code = mod.main()
    return code, capsys.readouterr().out


PHANTOM_F = {"model": "F-4", "variant": "F", "manufacturer": "McDonnell Douglas"}
WILDCAT = {"model": "F4F", "variant": "4", "manufacturer": "Grumman"}


def test_unscoped_f4f_claims_the_f4f_phantom(monkeypatch, capsys):
    types = [{"model": "F4F", "display_name": "Grumman F4F Wildcat", "aliases": []}]
    code, out = _run(monkeypatch, capsys, types, [PHANTOM_F, WILDCAT])
    assert code == 1 and "Grumman F4F Wildcat" in out and "McDonnell Douglas F-4 variant F" in out


def test_scoped_f4f_is_clean(monkeypatch, capsys):
    types = [{"model": "F4F", "display_name": "Grumman F4F Wildcat", "aliases": [],
              "manufacturer_scope": "Grumman|General Motors|Eastern"}]
    code, out = _run(monkeypatch, capsys, types, [PHANTOM_F, WILDCAT])
    assert code == 0 and "no collisions" in out


def test_alias_collisions_are_checked_and_intended_pairs_pass(monkeypatch, capsys):
    types = [{"model": "Harrier", "display_name": "Harrier",
              "aliases": [{"designation": "AV-8S", "manufacturer_scope": None}]}]
    av8s = {"model": "AV-8", "variant": "S", "manufacturer": "Hawker Siddeley"}
    code, _ = _run(monkeypatch, capsys, types, [av8s])
    assert code == 0                                   # same aircraft, listed as intended
    types[0]["aliases"] = [{"designation": "XY-1S", "manufacturer_scope": None}]
    code, out = _run(monkeypatch, capsys, types, [{"model": "XY-1", "variant": "S",
                                                   "manufacturer": "Other"}])
    assert code == 1 and "XY-1S" in out
