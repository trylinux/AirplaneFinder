"""scripts/plan_completeness.py -- the description classifier.

It only ever SUGGESTS: 'high' when the wording makes the part or the replica
the subject of the record, 'review' when the words merely appear. The traps
are records that mention somebody else's nose section or a replica bomb.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from plan_completeness import classify  # noqa: E402
import apply_completeness  # noqa: E402


@pytest.mark.parametrize("text, expected", [
    ("Concorde test fuselage section only, not a complete aircraft.", ("section", False, "high")),
    ("Nose section of a Vulcan B.2, kept in the cockpit hall.", ("cockpit", False, "high")),
    ("Cockpit only.", ("cockpit", False, "high")),
    ("Forward fuselage from a Boeing 747-100.", ("cockpit", False, "high")),
    ("Fuselage only; wings in store.", ("fuselage", False, "high")),
    ("Wreckage recovered from a Norwegian lake in 1982.", ("wreckage", False, "high")),
    ("A full-size replica built by volunteers in 1998.", ("complete", True, "high")),
    ("Built in 2003; the aircraft is a flying replica.", ("complete", True, "high")),
    ("Replica cockpit section only, made of plywood.", ("cockpit", True, "high")),
])
def test_the_exhibit_itself(text, expected):
    assert classify(text)[:3] == expected


@pytest.mark.parametrize("text, completeness, replica", [
    # Somebody else's nose section.
    ("Flown by 617 Sqn; displayed beside the nose section of a Vulcan.", "cockpit", False),
    # A replica of something that is not the aircraft.
    ("Dropped Fat Man on Nagasaki; a replica bomb is displayed beneath it.", "complete", True),
    ("Painted as a replica of the squadron commander's aircraft.", "complete", True),
])
def test_words_that_only_appear_go_to_review(text, completeness, replica):
    assert classify(text)[:3] == (completeness, replica, "review")


@pytest.mark.parametrize("text", [
    "", None, "British Airways Concorde 210.",
    "Restored 1994; marked as a 56th FG aircraft.",
    "Complete airframe on its undercarriage in Hall 2.",
])
def test_ordinary_records_are_left_alone(text):
    assert classify(text) is None


def test_one_review_reason_makes_the_whole_row_review():
    # Certainly a replica, only possibly a part: a person decides.
    assert classify("A full-scale replica; see also the nose section next door.")[2] == "review"


def _plan(tmp_path, *rows):
    path = tmp_path / "plan.tsv"
    path.write_text("decision\tid\tcompleteness\tis_replica\n" +
                    "".join("\t".join(r) + "\n" for r in rows), encoding="utf-8")
    return path


def test_apply_reads_only_accepted_rows(tmp_path):
    path = _plan(tmp_path, ("y", "1", "cockpit", "false"), ("", "2", "section", "false"),
                 ("n", "3", "wreckage", "true"), ("Y", "4", "complete", "true"))
    assert apply_completeness.read_plan(path) == [(1, "cockpit", False), (4, "complete", True)]


def test_apply_refuses_a_value_outside_the_vocabulary(tmp_path):
    with pytest.raises(ValueError, match="line 2"):
        apply_completeness.read_plan(_plan(tmp_path, ("y", "1", "nose", "false")))


def test_vocabulary_matches_the_model():
    import models
    assert apply_completeness.VALUES == models.AIRFRAME_COMPLETENESS_VALUES
