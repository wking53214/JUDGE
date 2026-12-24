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
