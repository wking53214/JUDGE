"""Test ids that carry the date or time they ran under are matched across the runs (0.27.0).

From the CIRCUIT held-out re-test of 2026-11-29: a test parametrized with the current clock got a new id on every run
(`test_x[00:06:55 2026-11-30]` then `test_x[00:06:59 2026-11-30]`), so the comparison by name saw a test removed and
another added and REJECTed every change, right or wrong. A gone id is now paired with a new one when the two differ only
by dates and times, the counts on both sides agree and the new ones passed. Anything less exact still counts as lost.
"""
from __future__ import annotations

from cns.suite import SuiteRun

from test_strict_evidence import _d

LOST = "a test that passed at the start did not pass at the end"


def _run(*named: tuple[str, str]) -> SuiteRun:
    words = [w for _, w in named]
    run = SuiteRun(ran=True, passed=words.count("passed"), failed=words.count("failed"), exit_code=0 if
                   "failed" not in words else 1)
    object.__setattr__(run, "test_outcomes", tuple(named))
    return run


BASE = ("t.py::test_ok", "passed")


def test_ids_that_differ_only_by_clock_time_are_the_same_tests():
    before = _run(BASE, ("t.py::test_dt[00:06:55 2026-11-30]", "passed"), ("t.py::test_dt[11-30-2026 00:06:55]", "passed"))
    after = _run(BASE, ("t.py::test_dt[00:06:59 2026-11-30]", "passed"), ("t.py::test_dt[11-30-2026 00:06:59]", "passed"))
    v = _d(suite_before=before, suite_after=after)
    assert v.decision == "ACCEPT", v.reasons
    assert any("only by a date or time" in r and r.startswith("2 test id(s)") for r in v.reasons)


def test_a_paired_test_that_failed_at_the_end_is_still_lost():
    before = _run(BASE, ("t.py::test_dt[00:06:55]", "passed"))
    after = _run(BASE, ("t.py::test_dt[00:06:59]", "failed"))
    assert _d(suite_before=before, suite_after=after).decision == "REJECT"


def test_unequal_counts_are_not_paired():
    before = _run(BASE, ("t.py::test_dt[00:06:55]", "passed"), ("t.py::test_dt[00:06:56]", "passed"))
    after = _run(BASE, ("t.py::test_dt[00:06:59]", "passed"), ("t.py::test_other", "passed"))
    v = _d(suite_before=before, suite_after=after)
    assert v.decision == "REJECT" and any(LOST in r for r in v.reasons)


def test_a_renamed_test_without_a_clock_in_the_name_is_still_lost():
    before = _run(BASE, ("t.py::test_a[1]", "passed"))
    after = _run(BASE, ("t.py::test_b[1]", "passed"))
    assert _d(suite_before=before, suite_after=after).decision == "REJECT"


def test_a_version_like_parameter_is_not_read_as_a_date():
    before = _run(BASE, ("t.py::test_v[1.2.10]", "passed"))
    after = _run(BASE, ("t.py::test_v[1.2.11]", "passed"))
    assert _d(suite_before=before, suite_after=after).decision == "REJECT"
