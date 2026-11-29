"""Every ACCEPT says that what the change claims to do was not checked (0.22.0).

The CIRCUIT benchmark (2026-11-29) found that on a target where nothing was left unmeasured, an upstream fix, a
comment-only patch that left the bug in place and a wrong patch were all ACCEPTed with the same reason. The rules are
unchanged; the verdict now says plainly what an ACCEPT does not cover. This test holds that sentence to every ACCEPT
and keeps it off every other verdict.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from judge import Judge
from judge.cli import evidence_from_data
from judge.seat import NOT_A_CORRECTNESS_CHECK

RUN = Path(__file__).resolve().parent / "fixtures" / "circuit_run"


def _judge(name: str, tmp_path: Path):
    case = json.loads((RUN / f"{name}.json").read_text(encoding="utf-8"))
    for path, text in case.get("files", {}).items():
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    return Judge().decide(evidence_from_data({**case["record"]["evidence"], "target": str(tmp_path)}))


def test_an_accept_says_the_claim_was_not_checked(tmp_path: Path) -> None:
    verdict = _judge("accept", tmp_path)
    assert verdict.decision == "ACCEPT"
    assert verdict.reasons[-1] == NOT_A_CORRECTNESS_CHECK
    assert "not that the change is correct" in NOT_A_CORRECTNESS_CHECK


@pytest.mark.parametrize("name", sorted(p.stem for p in RUN.glob("*.json") if p.stem != "accept"))
def test_no_other_verdict_carries_it(name: str, tmp_path: Path) -> None:
    verdict = _judge(name, tmp_path)
    assert verdict.decision != "ACCEPT"
    assert NOT_A_CORRECTNESS_CHECK not in verdict.reasons
