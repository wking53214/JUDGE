"""The recorded circuit run with signed evidence (README ROAD TO 1.0.0, must-have 2, phase 3), held to what was recorded.

`tests/fixtures/signed_run/` holds Warden's run records of 2026-12-24 as printed, the key registry and the log of the
SIGNET that signed them (its private keys were never outside its account's folder and are not here). These tests check
every signature again with the Judge in this checkout, judge the signed evidence again, and check that what was refused
then is refused now.
"""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
from typing import Any

import pytest
from conftest import need_signet

need_signet()

from judge import Judge  # noqa: E402
from judge.cli import evidence_from_data  # noqa: E402
from judge.signed_seat import SignedJudge  # noqa: E402

RUN = Path(__file__).resolve().parent / "fixtures" / "signed_run"
REGISTRY = (RUN / "registry.json").read_text(encoding="utf-8")
#: Printed by `signet registry` when the run was set up; Warden was given it with --evidence-root-key.
ROOT_KEY = "941facfcaf5085d1bcb27722ce08e142c3babc7e21f1590577ceab6ad48305c2"
SIGNET_ACCOUNT, WARDEN_ACCOUNT, OTHER_ACCOUNT = 996, 995, 994

#: Warden's decision, the Judge's verdict, and whether Warden put the tree back.
JUDGED = {
    "accept": ("ACCEPT", "ACCEPT", False),
    "reject": ("JUDGE_REJECTED", "REJECT", True),
    "hold": ("ACCEPT_UNVERIFIED", "INSUFFICIENT", True),
}
#: The attacks the Judge was asked about, and what its one reason says.
REFUSED = {
    "no_seal": "is not signed",
    "edited": "changed after it was signed, or signed over something else",
    "replay": "changed after it was signed, or signed over something else",
}


def _load(name: str) -> dict[str, Any]:
    data = json.loads((RUN / f"{name}.json").read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _package(name: str) -> dict[str, Any]:
    record = _load(name)["record"]
    return {"evidence": record["evidence"], **record["evidence_signature"]}


def _ask(package: object, binding: dict[str, str], root_key: str = ROOT_KEY):
    return SignedJudge().decide_signed(package, REGISTRY, root_key, 1, binding["run"], binding["change"])


def _untrusted(verdict, words: str = "") -> bool:
    return verdict.decision == "INSUFFICIENT" and len(verdict.reasons) == 1 \
        and "cannot be trusted" in verdict.reasons[0] and words in verdict.reasons[0]


def test_the_recorded_cases_are_the_ones_the_readme_names() -> None:
    assert {p.stem for p in RUN.glob("*.json")} == {*JUDGED, *REFUSED, "replay_uid", "registry"}


@pytest.mark.parametrize("name", sorted(JUDGED))
def test_each_signed_run_got_the_verdict_the_readme_names(name: str) -> None:
    record = _load(name)["record"]
    assert (record["decision"], record["verdict"]["decision"], record["put_back"]) == JUDGED[name]


@pytest.mark.parametrize("name", sorted({*JUDGED, *REFUSED}))
def test_each_run_was_the_live_circuit_with_the_judge_that_insists(name: str) -> None:
    record = _load(name)["record"]
    assert record["converged"] is True and record["unmeasured"] == [] and record["ghost_scan"]["status"] == "ok"
    evidence, versions = record["evidence"], record["versions"]
    assert len(evidence["attacks"]) == 28 and {a["status"] for a in evidence["attacks"]} == {"held"}
    judge = versions["seats"]["judge"]
    assert judge["spec"] == "judge.signed_seat:SignedJudge" and judge["isolated"] is True
    assert versions["warden"]["commit"] == "1a2bd3bc3646b987da368d8a4f03d2fc0716d1e5"  # Warden 1.3.0, tag v1.3.0
    assert judge["commit"] == "54a7e686d2b258b3388d5cae75a43ea11177810a"
    assert not any(versions[part]["dirty"] for part in ("warden", "ghost_tools", "swizzle", "assay")) and not judge["dirty"]


#: Where the recorded sentence about the claim test ends its first part, and what a Judge with the claim-test hardening
#: adds there when Warden gave no record of the changed lines, of the run with each change undone, or of the variants.
_CLAIM_SENTENCE = "so the change does what that test checks"
_NOT_CHECKED = ("; which of the changed lines it runs was not checked"
                "; whether it fails with each change undone was not fully checked"
                "; small wrong variants of the changed lines were not fully checked")


@pytest.mark.parametrize("name", sorted(JUDGED))
def test_each_signature_still_checks_and_the_evidence_gets_the_same_verdict(name: str, tmp_path: Path) -> None:
    case, package = _load(name), _package(name)
    # The signed evidence names the folder of the run, which is not here, so the seal is checked on it as it is and the
    # rules are asked about a copy that names a folder holding the same file.
    assert not _untrusted(_ask(package, package["binding"]))
    for path, text in case["files"].items():
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text(text, encoding="utf-8")
    verdict = Judge().decide(evidence_from_data({**package["evidence"], "target": str(tmp_path)}))
    recorded = case["record"]["verdict"]  # its `judge` label is "0+unknown": that Judge ran from a checkout, not an install
    # The Judge and the Warden of the recorded run are from before the claim-test hardening (A1 to A3): that Warden sent
    # none of the three extra facts, and this Judge now says so in its sentence about the claim test. The decision is the
    # recorded one, and nothing else in the reasons may differ: only the ACCEPT has that sentence.
    expected = [reason.replace(_CLAIM_SENTENCE, _CLAIM_SENTENCE + _NOT_CHECKED) for reason in recorded["reasons"]]
    assert (expected != recorded["reasons"]) == (name == "accept")
    assert (verdict.decision, list(verdict.reasons)) == (recorded["decision"], expected)


@pytest.mark.parametrize("name", sorted(JUDGED))
def test_no_recorded_package_survives_an_edit_a_lost_seal_another_run_or_another_root(name: str) -> None:
    package, other = _package(name), _package("hold" if name != "hold" else "accept")
    binding = package["binding"]
    edited = copy.deepcopy(package)
    edited["evidence"]["suite_after"]["passed"] += 1
    assert _untrusted(_ask(edited, binding), "changed after it was signed")
    assert _untrusted(_ask(package["evidence"], binding), "not signed")
    assert _untrusted(_ask(package, other["binding"]))
    assert _untrusted(_ask({**package, "binding": other["binding"]}, other["binding"]), "changed after it was signed")
    assert _untrusted(_ask({**package, "signature": other["signature"]}, binding), "changed after it was signed")
    assert _untrusted(_ask(package, binding, root_key="0" * 64))


@pytest.mark.parametrize("name", sorted(REFUSED))
def test_each_attack_was_refused_and_put_back_though_the_change_itself_was_good(name: str) -> None:
    case, accepted = _load(name), _load("accept")
    assert case["files"] == accepted["files"]
    record = case["record"]
    assert record["decision"] == "ACCEPT_UNVERIFIED" and record["put_back"] is True
    assert record["verdict"]["decision"] == "INSUFFICIENT" and len(record["verdict"]["reasons"]) == 1
    assert "cannot be trusted" in record["verdict"]["reasons"][0] and REFUSED[name] in record["verdict"]["reasons"][0]
    if name == "no_seal":
        assert "evidence_signature" not in record
    else:
        package = _package(name)
        assert list(_ask(package, package["binding"]).reasons) == record["verdict"]["reasons"]


def test_the_reused_signature_was_the_genuine_one_for_the_same_change_in_an_earlier_run() -> None:
    old, new = _package("accept"), _package("replay")
    assert new["signature"] == old["signature"] and new["binding"]["change"] == old["binding"]["change"]
    assert new["binding"]["run"] != old["binding"]["run"]


def test_told_signets_account_warden_sent_nothing_to_the_false_one_and_did_not_ask_the_judge() -> None:
    record = _load("replay_uid")["record"]
    assert record["decision"] == "ERROR" and record["put_back"] is True and not record["verdict"]
    assert f"runs as uid {OTHER_ACCOUNT}, not signet's uid {SIGNET_ACCOUNT}; nothing was sent" in record["reason"]


def test_signets_own_log_shows_who_asked_and_that_the_other_account_was_refused() -> None:
    log = [json.loads(line) for line in (RUN / "signet_log.jsonl").read_text(encoding="utf-8").splitlines()]
    signed = {e["signature_sha256"] for e in log if e["outcome"] == "signed" and e["uid"] == WARDEN_ACCOUNT}
    for name in (*JUDGED, "edited"):
        assert hashlib.sha256(bytes.fromhex(_package(name)["signature"])).hexdigest() in signed, name
    assert [(e["uid"], e["code"]) for e in log if e["outcome"] != "signed"] == [(OTHER_ACCOUNT, "not-allowed")]
