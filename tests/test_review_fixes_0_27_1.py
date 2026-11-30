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


# --- 0.27.2: the re-check's bypasses -----------------------------------------------------------------------------

def test_dates_that_are_test_data_are_not_paired():
    for was, now in (("t.py::test_leap[2000-2-29]", "t.py::test_leap[2004-2-29]"),
                     ("t.py::test_d[01:00:00]", "t.py::test_d[02:30:00]"),
                     ("t.py::test_d[1-2-2020]", "t.py::test_d[3-4-2021]"),
                     ("t.py::test_d[2026-11-30 10:00:00]", "t.py::test_d[2026-12-05 10:00:00]"),
                     ("t.py::test_d[2026-11-30 10:00:05]", "t.py::test_d[2026-11-30 10:00:01]")):
        v = _d(suite_before=_named(("t.py::ok", "passed"), (was, "passed")),
               suite_after=_named(("t.py::ok", "passed"), (now, "passed")))
        assert v.decision == "REJECT", (was, now)


def test_a_clock_reading_a_few_seconds_later_is_paired():
    v = _d(suite_before=_named(("t.py::ok", "passed"), ("t.py::test_dt[00:06:55 2026-11-30]", "passed")),
           suite_after=_named(("t.py::ok", "passed"), ("t.py::test_dt[00:06:59 2026-11-30]", "passed")))
    assert v.decision == "ACCEPT", v.reasons


DOC = 'def add(a, b):\n    """\n    >>> add(1, 2)\n    3\n    """\n    return a + b\n'


def _doc_run(tmp_path, extra_files):
    for rel, text in {"pkg/calc.py": DOC, "tests/test_other.py": "def test_x():\n    pass\n", **extra_files}.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text, encoding="utf-8")
    suite = _named(("tests/test_other.py::test_x", "passed"))
    return _d(target=str(tmp_path), changed=(("pkg/calc.py", "write"),), suite_before=suite, suite_after=suite)


def test_a_helper_or_conftest_that_runs_doctest_keeps_the_hold(tmp_path):
    assert _doc_run(tmp_path, {}).decision == "ACCEPT"
    for rel in ("tests/helpers.py", "conftest.py"):
        v = _doc_run(tmp_path / rel.replace("/", "_"), {rel: "import doctest\n"})
        assert v.decision == "INSUFFICIENT", rel


def test_a_claim_test_run_without_an_exit_code_is_held():
    from conftest import SHOWN_CLAIM_TEST
    claim = {**SHOWN_CLAIM_TEST, "after": {**SHOWN_CLAIM_TEST["after"], "exit_code": None}}
    v = _d(claim_test=claim)
    assert v.decision == "INSUFFICIENT" and any("exit code is missing" in r for r in v.reasons)
