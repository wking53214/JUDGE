"""Fixes from the independent review of the upgrade (0.27.1): clock pairing, deleted files and the skip message.

The review (CIRCUIT-benchmark runs/REVIEW-upgrade.md) found that dash-joined pytest parameter ids were read as dates,
that a deleted file was never read for the missing-package exception, and that any skip message naming a module passed.
"""
from __future__ import annotations

import subprocess

from cns.suite import SuiteRun

from test_strict_evidence import _d

LOST = "a test that passed at the start did not pass at the end"
PANDAS = "Skipped: could not import 'pandas': No module named 'pandas'"


def _named(*named):
    run = SuiteRun(ran=True, passed=sum(w == "passed" for _, w in named), skipped=sum(w == "skipped" for _, w in named),
                   exit_code=0)
    object.__setattr__(run, "test_outcomes", tuple(named))
    return run


def test_a_dash_joined_parameter_swap_is_still_lost():
    for was, now in (("t.py::test_r[0-10-20]", "t.py::test_r[5-10-20]"), ("t.py::test_r[16:90]", "t.py::test_r[4:30]"),
                     ("t.py::test_r[1764460015]", "t.py::test_r[1764460099]")):
        v = _d(suite_before=_named(("t.py::ok", "passed"), (was, "passed")),
               suite_after=_named(("t.py::ok", "passed"), (now, "passed")))
        assert v.decision == "REJECT" and any(LOST in r for r in v.reasons), (was, now)


def _git(root):
    for cmd in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "s"]):
        subprocess.run(["git", *cmd], cwd=root, check=True)


def test_deleting_a_file_that_uses_the_missing_package_keeps_the_hold(tmp_path):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "pandas_support.py").write_text("import pandas\n", encoding="utf-8")
    _git(tmp_path)
    (tmp_path / "pkg" / "pandas_support.py").unlink()
    run = _named(("t.py::ok", "passed"), ("t.py [collect]", "skipped"))
    object.__setattr__(run, "skip_reasons", (("t.py [collect]", PANDAS),))
    v = _d(target=str(tmp_path), changed=(("pkg/pandas_support.py", "delete"),), suite_before=run, suite_after=run)
    assert v.decision == "INSUFFICIENT" and "some tests did not run, so a code change cannot be shown safe" in v.reasons


def test_a_skip_message_without_pytests_own_tail_keeps_the_hold(tmp_path):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "a.py").write_text("x = 1\n", encoding="utf-8")
    run = _named(("t.py::ok", "passed"), ("t.py::s", "skipped"))
    object.__setattr__(run, "skip_reasons", (("t.py::s", "Skipped: could not import 'os'"),))
    v = _d(target=str(tmp_path), changed=(("pkg/a.py", "write"),), suite_before=run, suite_after=run)
    assert "some tests did not run, so a code change cannot be shown safe" in v.reasons


def test_an_import_error_before_is_named_as_such_in_the_accept():
    from conftest import SHOWN_CLAIM_TEST
    claim = {**SHOWN_CLAIM_TEST, "before": {**SHOWN_CLAIM_TEST["before"], "failed": 0, "errors": 1}}
    v = _d(claim_test=claim)
    assert v.decision == "ACCEPT" and "could not run before the change (it errored" in v.reasons[-1]
