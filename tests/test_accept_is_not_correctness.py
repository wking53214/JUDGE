"""What an ACCEPT says about correctness (0.22.0, with the claim test of 0.23.0).

The CIRCUIT benchmark (2026-11-29) found that on a target where nothing was left unmeasured, an upstream fix, a
comment-only patch that left the bug in place and a wrong patch were all ACCEPTed with the same reason. Since 0.22.0
an ACCEPT ends by saying what it does not cover: with a claim test that showed the change, that the test is the
claimant's; without one (possible only for prose, since 0.23.0 holds a code change without one), that the claim was
not checked at all. Neither sentence appears on any other verdict.
"""
from __future__ import annotations

from test_strict_evidence import _d

from judge.seat import NOT_A_CORRECTNESS_CHECK


def test_a_prose_accept_says_the_claim_was_not_checked():
    v = _d(scope="documentation", changed=(("README.md", "write"),), claim_test=None)
    assert v.decision == "ACCEPT" and v.reasons[-1] == NOT_A_CORRECTNESS_CHECK
    assert "not that the change is correct" in NOT_A_CORRECTNESS_CHECK


def test_a_code_accept_names_the_claim_test_and_its_limit():
    v = _d()
    assert v.decision == "ACCEPT"
    assert v.reasons[-1].startswith("the claim test (sha256 cccccccccccc) failed before the change and passed after it")
    assert "the test is the claimant's" in v.reasons[-1] and NOT_A_CORRECTNESS_CHECK not in v.reasons


def test_no_other_verdict_carries_either_sentence():
    for v in (_d(attacks=({"scenario": "x", "severity": "high", "status": "violated"},)), _d(claim_test=None)):
        assert v.decision != "ACCEPT"
        assert not any(r == NOT_A_CORRECTNESS_CHECK or r.startswith("the claim test (sha256") for r in v.reasons)
