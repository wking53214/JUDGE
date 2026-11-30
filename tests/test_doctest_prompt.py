"""The doctest prompt is no test when the measured suite collected nothing from the file (0.24.0).

From the CIRCUIT benchmark of 2026-11-29: every edit to tqdm's `_tqdm.py` was held because its docstrings hold `>>>`
examples, though the project's pytest settings never collect doctests. The suite names its tests (Warden since its
PR #83), and pytest names a doctest after its file (`pkg/calc.py::pkg.calc.add`), so the Judge can see whether the
suite it was shown ran any test from the file. Only the `>>>` mark is excused, and only when both runs name their tests.
"""
from __future__ import annotations

from cns.suite import SuiteRun

from test_embedded_tests import HOLDS_TESTS, _write
from test_strict_evidence import _d

DOC = 'def add(a, b):\n    """\n    >>> add(1, 2)\n    3\n    """\n    return a + b\n'


def _named(*ids: str) -> SuiteRun:
    run = SuiteRun(ran=True, passed=len(ids), exit_code=0)
    object.__setattr__(run, "test_outcomes", tuple((t, "passed") for t in ids))  # as Warden's pytest runner names them
    return run


def _judge(tmp_path, text=DOC, before=None, after=None, path="pkg/calc.py"):
    _write(tmp_path, path, text)
    # 0.27.1: every collected id must name a file in the project folder, as a real run's ids do.
    _write(tmp_path, "tests/test_other.py", "def test_x():\n    pass\n")
    kw = {}
    if before is not None:
        kw["suite_before"] = before
    if after is not None:
        kw["suite_after"] = after
    return _d(target=str(tmp_path), changed=((path, "write"),), **kw)


def test_prompt_only_file_not_collected_is_accepted(tmp_path):
    suite = _named("tests/test_other.py::test_x")
    v = _judge(tmp_path, before=suite, after=suite)
    assert v.decision == "ACCEPT", v.reasons


def test_prompt_in_a_file_the_suite_collected_from_is_held(tmp_path):
    suite = _named("tests/test_other.py::test_x", "pkg/calc.py::pkg.calc.add")
    v = _judge(tmp_path, before=suite, after=suite)
    assert v.decision == "INSUFFICIENT" and any(HOLDS_TESTS in r for r in v.reasons)


def test_collected_at_only_one_end_is_held(tmp_path):
    v = _judge(tmp_path, before=_named("tests/test_other.py::test_x"),
               after=_named("tests/test_other.py::test_x", "pkg/calc.py::pkg.calc.add"))
    assert v.decision == "INSUFFICIENT" and any(HOLDS_TESTS in r for r in v.reasons)


def test_without_test_names_the_prompt_still_holds(tmp_path):
    v = _judge(tmp_path)  # the default suites name no tests
    assert v.decision == "INSUFFICIENT" and any(HOLDS_TESTS in r for r in v.reasons)


def test_another_mark_beside_the_prompt_still_holds(tmp_path):
    suite = _named("tests/test_other.py::test_x")
    for extra in ("def test_add():\n    assert True\n", "import doctest\n", "import unittest\n", "class TestAdd:\n    pass\n"):
        v = _judge(tmp_path, text=DOC + extra, before=suite, after=suite)
        assert v.decision == "INSUFFICIENT" and any(HOLDS_TESTS in r for r in v.reasons), extra


def test_a_windows_style_id_still_matches_the_file(tmp_path):
    suite = _named("tests/test_other.py::test_x", "pkg\\\\calc.py::pkg.calc.add".replace("\\\\", "\\"))
    v = _judge(tmp_path, before=suite, after=suite)
    assert v.decision == "INSUFFICIENT"


def test_ids_with_a_prefix_from_a_parent_root_do_not_count(tmp_path):
    """0.27.1 (upgrade review): with pytest's root above the project, ids carry a prefix and name no file here, so
    which files were collected is unknown and the prompt holds."""
    suite = _named("parent/tests/test_other.py::test_x")
    v = _judge(tmp_path, before=suite, after=suite)
    assert v.decision == "INSUFFICIENT" and any(HOLDS_TESTS in r for r in v.reasons)


def test_a_collected_test_that_runs_doctest_itself_keeps_the_hold(tmp_path):
    """0.27.1 (upgrade review): a test calling doctest.testmod runs the examples under its own id."""
    suite = _named("tests/test_other.py::test_x")
    _write(tmp_path, "pkg/calc.py", DOC)
    v = _judge(tmp_path, before=suite, after=suite)
    assert v.decision == "ACCEPT", v.reasons
    _write(tmp_path, "tests/test_other.py", "import doctest\nimport pkg.calc\n\ndef test_x():\n    doctest.testmod(pkg.calc)\n")
    v = _d_again(tmp_path, suite)
    assert v.decision == "INSUFFICIENT" and any(HOLDS_TESTS in r for r in v.reasons)


def _d_again(tmp_path, suite):
    return _d(target=str(tmp_path), changed=(("pkg/calc.py", "write"),), suite_before=suite, suite_after=suite)
