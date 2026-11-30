"""The claim test rule (0.23.0; CNS 4.4.0 `Evidence.claim_test`; the owner's decision of 2026-11-29).

A code change is approved only with a test of the claimant's that failed before the change and passed after it. No claim
test is a hold; a test that passed before is a hold (it shows nothing); one that still fails after is harm; anything
unreadable is unknown, never fine. Prompted by the CIRCUIT benchmark: a fix, a no-op and a wrong patch were all
ACCEPTed on one bug.
"""
from __future__ import annotations

import copy

import pytest

from conftest import SHOWN_CLAIM_TEST
from test_strict_evidence import _d

from judge.seat import NO_CLAIM_TEST


def _claim(before=None, after=None, **top):
    c = copy.deepcopy(SHOWN_CLAIM_TEST)
    c["before"].update(before or {})
    c["after"].update(after or {})
    c.update(top)
    return c


def test_shown_claim_test_is_accepted():
    assert _d(claim_test=_claim()).decision == "ACCEPT"


def test_a_code_change_without_a_claim_test_is_held():
    v = _d(claim_test=None)
    assert v.decision == "INSUFFICIENT" and NO_CLAIM_TEST in v.reasons


def test_prose_needs_no_claim_test():
    assert _d(scope="documentation", changed=(("README.md", "write"),), claim_test=None).decision == "ACCEPT"


def test_a_claim_test_that_passed_before_shows_nothing_and_is_held():
    v = _d(claim_test=_claim(before={"passed": 1, "failed": 0, "exit_code": 0}))
    assert v.decision == "INSUFFICIENT" and any("already passed before the change" in r for r in v.reasons)


@pytest.mark.parametrize("after", [{"passed": 0, "failed": 1, "exit_code": 1}, {"passed": 1, "failed": 1, "errors": 1,
                                                                                "exit_code": 1}])
def test_a_claim_test_that_still_fails_after_is_harm(after):
    v = _d(claim_test=_claim(after=after))
    assert v.decision == "REJECT" and v.reasons[0].startswith("the claim test still fails after the change")


def test_an_error_before_counts_as_failing_before():
    assert _d(claim_test=_claim(before={"failed": 0, "errors": 1})).decision == "ACCEPT"


@pytest.mark.parametrize("after, said", [
    ({"passed": 0}, "passed nothing on the final tree"),
    ({"skipped": 1}, "did not run as a plain pass on the final tree"),
    ({"xfailed": 1}, "did not run as a plain pass on the final tree"),
    ({"xpassed": 1}, "did not run as a plain pass on the final tree"),
    ({"exit_code": 1}, "disagrees with its counts"),
    ({"reason": "pytest's report said exit 1 but the process exited 0"}, "Warden noted a problem"),
    ({"ran": False, "reason": "timed out"}, "it did not run (timed out)"),
    ({"passed": "1"}, "not a whole number"),
    ({"passed": True}, "not a whole number"),
])
def test_an_unclear_final_result_is_held(after, said):
    v = _d(claim_test=_claim(after=after))
    assert v.decision == "INSUFFICIENT" and any(said in r for r in v.reasons), v.reasons


@pytest.mark.parametrize("claim, said", [
    ("yes", "not a record"),
    ({"before": SHOWN_CLAIM_TEST["before"], "after": SHOWN_CLAIM_TEST["after"]}, "by its sha256"),
    ({**SHOWN_CLAIM_TEST, "sha256": "C" * 64}, "by its sha256"),
    ({**SHOWN_CLAIM_TEST, "sha256": "c" * 63}, "by its sha256"),
    ({**SHOWN_CLAIM_TEST, "before": None}, "before the change cannot be used: not given"),
    ({**SHOWN_CLAIM_TEST, "after": "green"}, "final tree cannot be used: not given"),
])
def test_an_unreadable_claim_test_is_held(claim, said):
    v = _d(claim_test=claim)
    assert v.decision == "INSUFFICIENT" and any(said in r for r in v.reasons), v.reasons


def test_harm_elsewhere_still_outranks_a_shown_claim_test():
    v = _d(attacks=({"scenario": "x", "severity": "high", "status": "violated"},))
    assert v.decision == "REJECT"


@pytest.mark.parametrize("after", [{"passed": 0, "errors": 1, "exit_code": 1}, {"passed": 1, "errors": 1, "exit_code": 1}])
def test_a_claim_test_that_only_errors_after_is_held_not_harm(after):
    """0.26.0: an error with nothing failed shows neither that the change works nor that it does not."""
    v = _d(claim_test=_claim(after=after))
    assert v.decision == "INSUFFICIENT" and any("errored on the final tree" in r for r in v.reasons), v.reasons
