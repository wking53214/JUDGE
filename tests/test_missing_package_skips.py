"""Skips for a missing optional package hold a code change again (0.28.0; the 0.25.0 exception is removed).

The 0.25.0 exception is described below as it was. It was removed in 0.28.0 because it judged "unrelated" only by
whether a changed file named the package: the CIRCUIT benchmark (U3, arm K5) had it ACCEPT a change that broke code
reached only by the skipped tests, and it applied to none of 14 real projects screened. The tests below that expect a
hold still hold; the one that expected ACCEPT now expects the hold, and the last one is the K5 case.

Skips for a missing optional package no longer hold a code change that does not touch it (0.25.0).

From the CIRCUIT benchmark of 2026-11-29: tqdm's pandas and keras tests were skipped because those packages were not in
the environment, and the "some tests did not run" rule then held every change, whatever it was. Warden's pytest runner
now gives each skip's message. The hold is lifted only when every test that did not run was skipped by
`pytest.importorskip` for a package that is not there, the skips agree with the tests by name, nothing was xfailed,
and no changed code file names one of those packages. Anything else keeps the hold.
"""
from __future__ import annotations

import pytest
from cns.suite import SuiteRun

from test_embedded_tests import _write
from test_strict_evidence import _d

HOLD = "some tests did not run, so a code change cannot be shown safe"
PANDAS = "Skipped: could not import 'pandas': No module named 'pandas'"


def _run(skips: dict[str, str], *, passed=("tests/test_a.py::test_ok",), xfailed=0, reasons=True, counted=None):
    outcomes = [(t, "passed") for t in passed] + [(t, "skipped") for t in skips]
    run = SuiteRun(ran=True, passed=len(passed), skipped=len(skips) if counted is None else counted, xfailed=xfailed,
                   exit_code=0)
    object.__setattr__(run, "test_outcomes", tuple(outcomes) + tuple((f"x{i}", "xfailed") for i in range(xfailed)))
    if reasons:
        object.__setattr__(run, "skip_reasons", tuple(skips.items()))
    return run


def _judge(tmp_path, run, text="def f():\n    return 1\n"):
    _write(tmp_path, "pkg/a.py", text)
    return _d(target=str(tmp_path), changed=(("pkg/a.py", "write"),), suite_before=run, suite_after=run)


def test_skips_for_a_missing_package_hold_a_code_change_again(tmp_path):
    v = _judge(tmp_path, _run({"tests/test_pd.py [collect]": PANDAS}))
    assert v.decision == "INSUFFICIENT" and HOLD in v.reasons, v.reasons
    assert not any("optional packages are not installed" in r for r in v.reasons)


def test_a_change_that_names_the_missing_package_is_still_held(tmp_path):
    v = _judge(tmp_path, _run({"tests/test_pd.py [collect]": PANDAS}), text="import pandas\n")
    assert v.decision == "INSUFFICIENT" and HOLD in v.reasons


@pytest.mark.parametrize("skips", [
    {"tests/test_b.py::test_slow": "Skipped: slow"},
    {"tests/test_pd.py [collect]": PANDAS, "tests/test_b.py::test_slow": "Skipped: slow"},
    {"tests/test_b.py::test_x": "Skipped: requires pandas"},
])
def test_any_other_skip_still_holds(tmp_path, skips):
    assert HOLD in _judge(tmp_path, _run(skips)).reasons


def test_without_skip_messages_the_hold_stands(tmp_path):
    assert HOLD in _judge(tmp_path, _run({"tests/test_pd.py [collect]": PANDAS}, reasons=False)).reasons


def test_an_xfail_still_holds(tmp_path):
    assert HOLD in _judge(tmp_path, _run({"tests/test_pd.py [collect]": PANDAS}, xfailed=1)).reasons


def test_skips_that_disagree_with_the_count_still_hold(tmp_path):
    v = _judge(tmp_path, _run({"tests/test_pd.py [collect]": PANDAS}, counted=2))
    assert v.decision == "INSUFFICIENT"


def test_an_unreadable_skip_list_is_not_fine(tmp_path):
    run = _run({"tests/test_pd.py [collect]": PANDAS})
    object.__setattr__(run, "skip_reasons", "pandas")
    v = _judge(tmp_path, run)
    assert v.decision == "INSUFFICIENT" and any("skip_reasons" in r for r in v.reasons), v.reasons


def test_a_change_that_breaks_code_only_skipped_tests_reach_is_held(tmp_path):
    """CIRCUIT benchmark U3 arm K5: the changed file does not name the missing package, but the skipped tests are the
    only ones that reach the code it breaks. 0.27.2 ACCEPTed it; it must be held."""
    _write(tmp_path, "pkg/ordered.py", "import sortedcontainers\nfrom pkg.a import rect\n")
    v = _judge(tmp_path, _run({"tests/test_ordered.py [collect]":
                               "Skipped: could not import 'sortedcontainers': No module named 'sortedcontainers'"}),
               text="def rect(w, h):\n    return w + h\n")
    assert v.decision == "INSUFFICIENT" and HOLD in v.reasons, v.reasons
