"""import_saved_pages: a page saved by hand (plain HTML or quoted-printable .mhtml) is read and
matched to the right fixture by both clubs and the date; a wrong date is refused.

Run: py -m pytest -q tests
"""
import json
import os
import quopri
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from epl.import_saved_pages import find_fixture, read_page  # noqa: E402
from epl.scrape_whoscored import extract_mcd, load_schedule  # noqa: E402

MCD = {"home": {"name": "Arsenal", "scores": {"fulltime": "3"}},
       "away": {"name": "Coventry City", "scores": {"fulltime": "0"}},
       "startTime": "2026-08-21T19:00:00", "events": [{"id": 1}], "score": "3 : 0"}


def _html(mcd):
    return ("<script>var args = { matchId: 1, matchCentreData: " + json.dumps(mcd) +
            ", matchCentreEventTypeJson: {} };</script>")


def test_html_and_mhtml(tmp_path):
    a = tmp_path / "a.html"
    a.write_text(_html(MCD), encoding="utf-8")
    b = tmp_path / "b.mhtml"
    b.write_bytes(b"Content-Transfer-Encoding: quoted-printable\n\n" + quopri.encodestring(_html(MCD).encode()))
    for p in (a, b):
        mcd = extract_mcd(read_page(p))
        assert mcd and mcd["events"]
        f = find_fixture(mcd, load_schedule("2026-27"))
        assert f and f["home"] == "Arsenal" and f.get("matchday") == 1


def test_wrong_date_is_refused():
    mcd = dict(MCD, startTime="2025-08-21T19:00:00")
    assert find_fixture(mcd, load_schedule("2026-27")) is None


def test_fotmob_extras_survive_a_saved_page(tmp_path):
    """A FotMob-only match keeps its FotMob player ids (photos) and shots when its WhoScored page comes in."""
    from epl.import_saved_pages import carry_fotmob_extras, fotmob_extras

    old = tmp_path / "old.json"
    old.write_text(json.dumps({"events": [], "_fotmob_player_ids": [{"fotmob_id": 7}],
                               "_fotmob_shots": [{"xg": 0.1}], "_fotmob_coords": "", "_sources": ["fotmob"]}),
                   encoding="utf-8")
    kept = fotmob_extras(old)
    assert set(kept) == {"_fotmob_player_ids", "_fotmob_shots"}   # empty values are not kept
    new = tmp_path / "new.json"
    new.write_text(json.dumps({"events": [{"id": 1}], "_sources": ["whoscored"], "_fotmob_player_ids": []}),
                   encoding="utf-8")
    carry_fotmob_extras(new, kept)
    d = json.loads(new.read_text(encoding="utf-8"))
    assert d["_fotmob_player_ids"] == [{"fotmob_id": 7}] and d["_fotmob_shots"] == [{"xg": 0.1}]
    assert d["_sources"] == ["whoscored"] and d["events"] == [{"id": 1}]
