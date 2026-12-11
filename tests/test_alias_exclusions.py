"""Aliases must not name a different aircraft type.

See scripts/alias_exclusions.py: the family-keyed name table merged UH-1 and
AH-1 (both "H-1"), so every Huey carried the Cobra names. These tests pin the
exclusion table's shape and the behaviour the clean-up and the name pass rely on.
"""
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import alias_exclusions as ax  # noqa: E402
import plan_alias_cleanup as pac  # noqa: E402


def test_table_loads_and_every_row_is_complete():
    rows = ax.load()
    assert len(rows) >= 50
    for r in rows:
        assert r["models"], r
        assert r["names"], r
        assert r["reason"] and len(r["reason"]) > 10, r


def test_huey_loses_cobra_names_but_keeps_its_own():
    kept, dropped = ax.clean("UH-1", "H", ["Huey", "Iroquois", "Cobra", "SeaCobra",
                                           "Super Cobra", "King Cobra", "Twin Huey", "UH1H"])
    assert kept == ["Huey", "Iroquois", "UH1H"]
    assert {d for d, _ in dropped} == {"Cobra", "SeaCobra", "Super Cobra", "King Cobra", "Twin Huey"}


def test_twin_huey_stays_on_the_twin():
    assert ax.excluded("UH-1", "N", "Twin Huey") is None
    assert ax.excluded("UH-1", "H", "TwinHuey")


def test_cobra_loses_huey_names_but_keeps_huey_cobra():
    kept, _ = ax.clean("AH-1", "F", ["Cobra", "HueyCobra", "Huey Cobra", "Huey", "Iroquois"])
    assert kept == ["Cobra", "HueyCobra", "Huey Cobra"]


@pytest.mark.parametrize("model,variant,name,expect_dropped", [
    ("F-4", "D", "Kurnass", True),
    ("F-4", "E", "Kurnass", False),
    ("F-4", "", "Kurnass 2000", False),       # variant unknown: do not guess
    ("F-5", "A", "Tiger II", True),
    ("F-5", "E", "Tiger II", False),
    ("F-5", "E", "Freedom Fighter", True),
    ("F-5", "B", "Freedom Fighter", False),
    ("F/A-18", "A", "Super Hornet", True),
    ("F/A-18", "E", "Super Hornet", False),
    ("A-6", "E", "Prowler", True),
    ("KC-135", "A", "Stratolifter", True),
    ("C-47", "A", "Skytrain II", True),
    ("C-47", "A", "Dakota", False),
    ("T-28", "B", "Fennec", True),
    ("T-28", "A", "Fennec", False),
    ("uh-1", "h", "sea cobra", True),          # case and spacing folded
    ("BF 109", "G", "Buchón", True),           # accents folded
])
def test_scoped_cases(model, variant, name, expect_dropped):
    assert bool(ax.excluded(model, variant, name)) is expect_dropped


def test_unlisted_model_is_untouched():
    assert ax.excluded("B-17", "G", "Cobra") is None
    assert ax.excluded("", "", "Cobra") is None


def test_keep_regexes_compile_and_models_are_upper():
    for r in ax.load():
        assert all(m == m.upper() for m in r["models"])
        if r["keep"] is not None:
            assert isinstance(r["keep"], re.Pattern)


def test_plan_sends_full_kept_list_and_skips_clean_records():
    aircraft = {
        1: (10, {"id": 1, "model": "UH-1", "variant": "H", "tail_number": "66-1",
                 "aliases": ["Huey", "Cobra", "UH1H"]}),
        2: (10, {"id": 2, "model": "UH-1", "variant": "H", "tail_number": "66-2",
                 "aliases": ["Huey"]}),
    }
    patches, stats = pac.plan(aircraft)
    assert len(patches) == 1
    p = patches[0]
    assert p["id"] == 1 and p["museum_id"] == 10
    assert p["expect"] == ["UH-1", "66-1"]
    assert p["set"] == {"aliases": ["Huey", "UH1H"]}
    assert stats[("UH-1", "Cobra")] == 1
