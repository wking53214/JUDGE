"""A1 of the claim-test hardening (0.29.0): a claim test that never runs the changed lines is held.

Warden counts, per hunk of the change, the changed executable lines and how many the claim test ran. A hunk with lines
and none run is a hold; a record that cannot be read is a hold; an absent or unchecked record is not a hold, and the
ACCEPT sentence says the lines were not checked.
"""
from __future__ import annotations

import pytest

from test_claim_test_rule import _claim
from test_strict_evidence import _d


def _lines(*hunks, checked=True):
    return {"checked": checked, "files": [{"file": "pkg/mod.py", "hunks": [{"executable": n, "executed": r}
                                                                           for n, r in hunks]}]}


def _with(lines):
    return _claim(after={"changed_lines": lines})


def test_every_hunk_run_is_accepted_and_the_sentence_says_so():
    v = _d(claim_test=_with(_lines((2, 2), (1, 1))))
    assert v.decision == "ACCEPT" and "it runs every changed part of the code" in v.reasons[-1]


def test_a_partly_run_hunk_is_accepted():
    assert _d(claim_test=_with(_lines((4, 1)))).decision == "ACCEPT"


def test_a_hunk_the_claim_test_never_runs_is_held_and_named():
    v = _d(claim_test=_with(_lines((3, 3), (2, 0))))
    assert v.decision == "INSUFFICIENT"
    assert any("never runs some of the lines" in r and "pkg/mod.py (change 2, 2 lines)" in r for r in v.reasons)


def test_no_line_record_is_not_a_hold_and_the_sentence_says_not_checked():
    v = _d(claim_test=_claim())
    assert v.decision == "ACCEPT" and "was not checked" in v.reasons[-1] and "changed lines it runs" in v.reasons[-1]


def test_a_record_marked_not_checked_is_not_a_hold_and_says_not_checked():
    v = _d(claim_test=_with({"checked": False, "why": "the starting files were not kept"}))
    assert v.decision == "ACCEPT" and "which of the changed lines it runs was not checked" in v.reasons[-1]


@pytest.mark.parametrize("bad", [
    "text", {"checked": "yes"}, {"checked": True}, {"checked": True, "files": "x"},
    {"checked": True, "files": [{"file": "a.py", "hunks": [{"executable": 1, "executed": 2}]}]},
    {"checked": True, "files": [{"file": "a.py", "hunks": [{"executable": True, "executed": 1}]}]},
    {"checked": True, "files": [{"file": 3, "hunks": []}]},
    {"checked": True, "files": [{"file": "a.py", "hunks": "x"}]},
])
def test_a_line_record_that_cannot_be_read_is_unknown_never_fine(bad):
    v = _d(claim_test=_with(bad))
    assert v.decision == "INSUFFICIENT" and any("cannot be read" in r for r in v.reasons)


# A2 (0.30.0): the run with each change undone.
def _rev(*outcomes, skipped=0, checked=True):
    return {"checked": checked, "skipped": skipped,
            "results": [{"file": "pkg/mod.py", "hunk": n, "outcome": o} for n, o in enumerate(outcomes, 1)]}


def _with_rev(rev):
    return _claim(after={"hunk_revert": rev})


def test_every_change_caught_is_accepted_and_the_sentence_says_so():
    v = _d(claim_test=_with_rev(_rev("caught", "caught")))
    assert v.decision == "ACCEPT" and "it fails when any one change is undone" in v.reasons[-1]


def test_a_change_that_survives_being_undone_is_held_and_named():
    v = _d(claim_test=_with_rev(_rev("caught", "survived")))
    assert v.decision == "INSUFFICIENT"
    assert any("does not test that change" in r and "pkg/mod.py (change 2)" in r for r in v.reasons)


@pytest.mark.parametrize("rev", [_rev("caught", "unknown"), _rev("caught", skipped=3),
                                 {"checked": False, "why": "files not kept"}])
def test_an_unfinished_revert_check_is_not_a_hold_and_says_so(rev):
    v = _d(claim_test=_with_rev(rev))
    assert v.decision == "ACCEPT" and "with each change undone was not fully checked" in v.reasons[-1]


def test_no_revert_record_says_not_fully_checked():
    v = _d(claim_test=_claim())
    assert v.decision == "ACCEPT" and "with each change undone was not fully checked" in v.reasons[-1]


@pytest.mark.parametrize("bad", ["x", {"checked": "yes"}, {"checked": True, "results": "x", "skipped": 0},
                                 {"checked": True, "results": [], "skipped": -1},
                                 {"checked": True, "results": [{"file": "a.py", "hunk": 1, "outcome": "fine"}],
                                  "skipped": 0},
                                 {"checked": True, "results": [{"file": 1, "hunk": 1, "outcome": "caught"}],
                                  "skipped": 0}])
def test_a_revert_record_that_cannot_be_read_is_unknown_never_fine(bad):
    v = _d(claim_test=_with_rev(bad))
    assert v.decision == "INSUFFICIENT" and any("cannot be read" in r for r in v.reasons)
