"""Rules that turn website-verification evidence into presence levels
(scripts/build_presence_backfill.py). Conservative by design: only the
museum's own, live page naming the airframe earns 'confirmed'."""
import json

import pytest

import scripts.build_presence_backfill as bp

D = "2026-12-08"
URL = "https://museum.example/c-130"


def fact(**kw):
    base = {"status": "on_display", "confidence": "high", "url": URL, "issues": []}
    base.update(kw)
    return base


class TestClassify:
    def test_high_with_url_is_confirmed_and_dated(self):
        assert bp.classify(fact(), D)[:3] == ("confirmed", D, URL)

    def test_medium_is_listed(self):
        assert bp.classify(fact(confidence="medium"), D)[0] == "listed"

    def test_low_is_reported_without_url(self):
        assert bp.classify(fact(confidence="low"), D)[:3] == ("reported", D, None)

    @pytest.mark.parametrize("status", ["not_on_site", "elsewhere", "NOT_ON_SITE"])
    def test_absent_from_the_museum_list_is_unverified(self, status):
        assert bp.classify(fact(status=status), D)[0] == "unverified"

    def test_unreadable_site_is_reported_even_if_marked_high(self):
        assert bp.classify(fact(issues=["unverified: site unreachable"]), D)[0] == "reported"

    def test_stored_copy_is_never_confirmed_and_undated(self):
        level, when, url, _ = bp.classify(fact(issues=["matched on stored copy"]), D)
        assert (level, when, url) == ("listed", None, URL)
        assert bp.classify(fact(confidence="low", issues="stored copy"), D)[0] == "reported"

    def test_no_url_cannot_be_confirmed(self):
        assert bp.classify(fact(url=None), D)[0] == "reported"

    @pytest.mark.parametrize("bad", ["javascript:alert(1)", "museum.example", "https://u:p@x.example/", "https://x.example/a b"])
    def test_unsafe_url_is_dropped(self, bad):
        assert bp.classify(fact(url=bad), D)[0] == "reported"


class TestBuild:
    def test_latest_batch_wins_and_gone_links_are_skipped(self, tmp_path):
        (tmp_path / "b2").mkdir(); (tmp_path / "b20").mkdir()
        (tmp_path / "b2" / "facts_7.json").write_text(json.dumps({"1": fact(confidence="low"), "2": fact()}))
        (tmp_path / "b20" / "facts_7.json").write_text(json.dumps({"1": fact()}))
        ev = bp.load_evidence(tmp_path)
        assert ev[(1, 7)][2] == "b20"
        exhibits = [{"id": 50, "museum_id": 7, "aircraft": {"id": 1}, "presence_confidence": "unverified"}]
        rows, summary = bp.build(ev, exhibits)
        assert [r["id"] for r in rows] == [50]
        assert rows[0]["presence_confidence"] == "confirmed" and rows[0]["expect"] == "unverified"
        assert rows[0]["verified_at"] == "2026-12-09"
        assert summary["link gone (deleted or relinked since)"] == 1

    def test_expect_carries_the_current_level(self, tmp_path):
        (tmp_path / "b20").mkdir()
        (tmp_path / "b20" / "facts_7.json").write_text(json.dumps({"1": fact()}))
        rows, _ = bp.build(bp.load_evidence(tmp_path),
                           [{"id": 5, "museum_id": 7, "aircraft": {"id": 1}, "presence_confidence": "listed"}])
        assert rows[0]["expect"] == "listed"

    def test_no_row_when_already_unverified_and_still_unverified(self, tmp_path):
        (tmp_path / "b20").mkdir()
        (tmp_path / "b20" / "facts_7.json").write_text(json.dumps({"1": fact(status="not_on_site")}))
        rows, summary = bp.build(bp.load_evidence(tmp_path),
                                 [{"id": 5, "museum_id": 7, "aircraft": {"id": 1}}])
        assert rows == [] and summary["already unverified"] == 1
