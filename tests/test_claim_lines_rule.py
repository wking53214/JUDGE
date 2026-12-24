"""A1 of the claim-test hardening: a claim test that never runs the changed lines is held.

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


# A2: the run with each change undone.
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


# A3: small wrong variants of the changed lines.
def _mut(*outcomes, checked=True):
    return {"checked": checked, "total": len(outcomes),
            "results": [{"file": "pkg/mod.py", "line": 10 + n, "what": "comparison flipped", "outcome": o}
                        for n, o in enumerate(outcomes)]}


def _with_mut(rec):
    return _claim(after={"mutants": rec})


def test_most_variants_caught_is_accepted_and_the_sentence_says_so():
    v = _d(claim_test=_with_mut(_mut("caught", "caught", "caught", "survived")))  # 3 of 4 = 75 percent
    assert v.decision == "ACCEPT" and "it catches 3 of 4 small wrong variants of the changed lines" in v.reasons[-1]


def test_too_few_variants_caught_is_held_and_names_survivors():
    v = _d(claim_test=_with_mut(_mut("caught", "survived", "survived", "survived")))  # 25 percent
    assert v.decision == "INSUFFICIENT"
    assert any("catches only 1 of 4" in r and "pkg/mod.py line 11" in r for r in v.reasons)


def test_the_bar_is_exactly_seventy_percent():
    assert _d(claim_test=_with_mut(_mut(*["caught"] * 7, *["survived"] * 3))).decision == "ACCEPT"
    assert _d(claim_test=_with_mut(_mut(*["caught"] * 6, *["survived"] * 4))).decision == "INSUFFICIENT"


def test_a_tiny_change_whose_only_variants_all_survive_is_held():
    v = _d(claim_test=_with_mut(_mut("survived", "survived")))
    assert v.decision == "INSUFFICIENT" and any("catches only 0 of 2" in r for r in v.reasons)


@pytest.mark.parametrize("rec", [_mut(), {"checked": False, "why": "no line record"}])
def test_no_variants_to_run_is_not_a_hold_and_says_not_fully_checked(rec):
    v = _d(claim_test=_with_mut(rec))
    assert v.decision == "ACCEPT" and "small wrong variants of the changed lines were not fully checked" in v.reasons[-1]


def test_no_variant_record_says_not_fully_checked():
    v = _d(claim_test=_claim())
    assert v.decision == "ACCEPT" and "small wrong variants of the changed lines were not fully checked" in v.reasons[-1]


@pytest.mark.parametrize("bad", ["x", {"checked": "yes"}, {"checked": True, "results": "x", "total": 1},
                                 {"checked": True, "results": [], "total": -1},
                                 {"checked": True, "total": 1, "results": [
                                     {"file": "a.py", "line": 1, "what": "x", "outcome": "fine"}]},
                                 {"checked": True, "total": 1, "results": [
                                     {"file": "a.py", "line": True, "what": "x", "outcome": "caught"}]}])
def test_a_variant_record_that_cannot_be_read_is_unknown_never_fine(bad):
    v = _d(claim_test=_with_mut(bad))
    assert v.decision == "INSUFFICIENT" and any("cannot be read" in r for r in v.reasons)


# Review fixes (CIRCUIT-benchmark runs/REVIEW-claim-hardening.md).
def test_h3_every_variant_run_unknown_is_a_hold():
    v = _d(claim_test=_with_mut(_mut("unknown", "unknown", "unknown")))
    assert v.decision == "INSUFFICIENT" and any("came back unknown (3 runs)" in r for r in v.reasons)


def test_h3_every_undone_change_run_unknown_is_a_hold_but_some_unknown_is_not():
    all_unknown = _d(claim_test=_with_rev(_rev("unknown", "unknown")))
    assert all_unknown.decision == "INSUFFICIENT" and any("came back unknown (2 runs)" in r for r in all_unknown.reasons)
    assert _d(claim_test=_with_rev(_rev("caught", "unknown"))).decision == "ACCEPT"


def test_h1_a_line_record_warden_could_not_read_is_a_hold():
    v = _d(claim_test=_claim(after={"changed_lines": {"checked": False, "unreadable": True, "why": "x"}}))
    assert v.decision == "INSUFFICIENT" and any("may have ended its own run" in r for r in v.reasons)


def test_m2_crash_only_variants_cannot_dilute_the_share():
    results = ([{"file": "a.py", "line": 1, "what": "comparison flipped", "outcome": "survived"},
                {"file": "a.py", "line": 1, "what": "number shifted by one", "outcome": "survived"}]
               + [{"file": "a.py", "line": 2 + n, "what": "statement dropped", "outcome": "caught"} for n in range(7)])
    v = _d(claim_test=_with_mut({"checked": True, "total": 9, "results": results}))
    assert v.decision == "INSUFFICIENT" and any("catches only 0 of 2" in r for r in v.reasons)


def test_m2_crash_only_variants_count_when_nothing_else_was_decided():
    results = [{"file": "a.py", "line": n, "what": "statement dropped", "outcome": "caught"} for n in range(1, 4)]
    v = _d(claim_test=_with_mut({"checked": True, "total": 3, "results": results}))
    assert v.decision == "ACCEPT" and "it catches 3 of 3 small wrong variants" in v.reasons[-1]


def test_m3_an_empty_file_list_does_not_claim_every_part_ran():
    v = _d(claim_test=_claim(after={"changed_lines": {"checked": True, "files": [], "skipped": 0}}))
    assert v.decision == "ACCEPT" and "which of the changed lines it runs was not checked" in v.reasons[-1]


def test_m3_empty_revert_results_do_not_claim_every_change_was_undone():
    v = _d(claim_test=_with_rev({"checked": True, "results": [], "skipped": 0}))
    assert v.decision == "ACCEPT" and "with each change undone was not fully checked" in v.reasons[-1]


def test_m3_the_sentence_names_changed_files_that_could_not_be_read():
    lines = {"checked": True, "skipped": 2, "files": [{"file": "a.py", "hunks": [{"executable": 1, "executed": 1}]}]}
    v = _d(claim_test=_claim(after={"changed_lines": lines}))
    assert v.decision == "ACCEPT" and "2 changed Python files could not be read and were not checked" in v.reasons[-1]


# Fixes from the second review, made when this work was brought onto main (finding F-009, 2026-12-24).


def _variant(n, what, outcome):
    return {"file": "a.py", "line": n, "what": what, "outcome": outcome}


def test_f009_a_surviving_crash_only_variant_always_counts():
    # One caught comparison beside nine dropped statements the claim test missed is 1 of 10, not 1 of 1.
    results = ([_variant(1, "comparison flipped", "caught")]
               + [_variant(2 + n, "statement dropped", "survived") for n in range(9)])
    v = _d(claim_test=_with_mut({"checked": True, "total": 10, "results": results}))
    assert v.decision == "INSUFFICIENT" and any("catches only 1 of 10" in r for r in v.reasons)


def test_f009_a_surviving_return_value_variant_counts_beside_strong_survivors_too():
    results = ([_variant(n, "comparison flipped", "caught") for n in range(1, 8)]
               + [_variant(8, "number shifted by one", "survived"), _variant(9, "return value dropped", "survived"),
                  _variant(10, "return value dropped", "survived"), _variant(11, "statement dropped", "survived")])
    v = _d(claim_test=_with_mut({"checked": True, "total": 11, "results": results}))
    assert v.decision == "INSUFFICIENT" and any("catches only 7 of 11" in r for r in v.reasons)


def test_f009_caught_crash_only_variants_are_still_left_out_beside_a_surviving_one():
    # Seven caught dropped statements do not lift a test that caught nothing else and missed one dropped statement...
    results = ([_variant(1, "comparison flipped", "survived")]
               + [_variant(2 + n, "statement dropped", "caught") for n in range(7)]
               + [_variant(9, "statement dropped", "survived")])
    v = _d(claim_test=_with_mut({"checked": True, "total": 9, "results": results}))
    assert v.decision == "INSUFFICIENT" and any("catches only 0 of 2" in r for r in v.reasons)
    # ...and one survivor among strong catches is counted, and the share can still pass.
    results = ([_variant(n, "comparison flipped", "caught") for n in range(1, 8)]
               + [_variant(8, "statement dropped", "survived")])
    v = _d(claim_test=_with_mut({"checked": True, "total": 8, "results": results}))
    assert v.decision == "ACCEPT" and "it catches 7 of 8 small wrong variants" in v.reasons[-1]


def test_f009_the_sentence_names_the_variants_that_could_not_be_told_or_were_not_run():
    results = ([_variant(1, "comparison flipped", "caught")]
               + [_variant(2 + n, "comparison flipped", "unknown") for n in range(50)])
    v = _d(claim_test=_with_mut({"checked": True, "total": 60, "results": results}))
    assert v.decision == "ACCEPT"
    assert ("it catches 1 of 1 small wrong variants of the changed lines (50 more could not be told and 9 more were "
            "not run)") in v.reasons[-1]
    v = _d(claim_test=_with_mut({"checked": True, "total": 1, "results": results[:1]}))
    assert "it catches 1 of 1 small wrong variants of the changed lines; the test is" in v.reasons[-1]


def test_f009_more_results_than_the_total_is_a_record_that_cannot_be_read():
    results = [_variant(1, "comparison flipped", "caught")]
    v = _d(claim_test=_with_mut({"checked": True, "total": 0, "results": results}))
    assert v.decision == "INSUFFICIENT" and any("small wrong variants cannot be read" in r for r in v.reasons)


@pytest.mark.parametrize("lines", [
    {"checked": True, "files": [{"file": "a.py", "hunks": []}], "skipped": 0},
    {"checked": True, "files": [{"file": "a.py", "hunks": [{"executable": 0, "executed": 0}]}], "skipped": 0},
])
def test_f009_a_line_record_that_counts_no_executable_line_does_not_claim_every_part_ran(lines):
    v = _d(claim_test=_with(lines))
    assert v.decision == "ACCEPT" and "which of the changed lines it runs was not checked" in v.reasons[-1]
    assert "it runs every changed part" not in v.reasons[-1]


@pytest.mark.parametrize("after, said", [
    ({"changed_lines": {"checked": False, "unreadable": 1, "why": "x"}}, "changed lines it ran cannot be read"),
    ({"changed_lines": {"checked": False, "unreadable": "true", "why": "x"}}, "changed lines it ran cannot be read"),
    ({"changed_lines": {"checked": False, "files": [{"file": "a.py", "hunks": [{"executable": 3, "executed": 0}]}]}},
     "changed lines it ran cannot be read"),
    ({"hunk_revert": {"checked": False, "results": [{"file": "a.py", "hunk": 1, "outcome": "survived"}], "skipped": 0}},
     "each change undone cannot be read"),
    ({"mutants": {"checked": False, "total": 1, "results": [_variant(1, "comparison flipped", "survived")]}},
     "small wrong variants cannot be read"),
])
def test_f009_an_unchecked_record_that_carries_results_or_an_odd_flag_is_a_hold(after, said):
    v = _d(claim_test=_claim(after=after))
    assert v.decision == "INSUFFICIENT" and any(said in r for r in v.reasons)

