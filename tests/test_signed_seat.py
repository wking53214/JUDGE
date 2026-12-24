"""``SignedJudge``, the Judge a live run seats when only signed evidence counts (must-have 2, phase 3)."""

import dataclasses
import json

import pytest
from conftest import need_signet

need_signet()

from test_bound_evidence import CHANGE, RUN, _bound  # noqa: E402
from test_signed_evidence import World, _evidence, _file, _run  # noqa: E402

from judge import Judge, cli, signed  # noqa: E402
from judge.signed_seat import SignedJudge  # noqa: E402

RED = {"ran": True, "passed": 10, "failed": 2, "exit_code": 1}


@pytest.fixture
def world() -> World:
    return World()


def _ask(w: World, package: object, **change: object):
    call = {"registry_text": w.v1_text, "root_key": w.root_hex, "min_version": 1, "run": RUN, "change": CHANGE, **change}
    return SignedJudge().decide_signed(package, *call.values())


def _refused(verdict, *words: str) -> None:
    assert verdict.decision == "INSUFFICIENT" and len(verdict.reasons) == 1
    for word in ("cannot be trusted", "nothing can be approved", *words):
        assert word in verdict.reasons[0], verdict.reasons


def test_plain_evidence_that_the_ordinary_judge_accepts_is_never_accepted():
    evidence = cli.evidence_from_data(_evidence())
    assert Judge().decide(evidence).decision == "ACCEPT"
    _refused(SignedJudge().decide(evidence), "not signed")


def test_plain_evidence_handed_over_as_a_package_is_refused(world):
    _refused(_ask(world, _evidence()), "not signed")


@pytest.mark.parametrize("change,decision", [({}, "ACCEPT"), ({"suite_after": RED}, "REJECT"), ({"unmeasured": ["ghost"]}, "INSUFFICIENT")])
def test_signed_evidence_gets_the_verdict_and_reasons_of_the_ordinary_judge(world, change, decision):
    evidence = {**_evidence(), **change}
    verdict = _ask(world, _bound(world, evidence))
    assert verdict.decision == decision
    assert dataclasses.asdict(verdict) == dataclasses.asdict(Judge().decide(cli.evidence_from_data(evidence)))


def test_the_live_verdict_is_the_one_judge_decide_gives_later(world, tmp_path, capsys):
    package = _bound(world)
    _, later = _run(tmp_path, capsys, world, package, "--require-signed", "--expect-run", RUN, "--expect-change", CHANGE)
    assert json.loads(json.dumps(dataclasses.asdict(_ask(world, package)))) == later


def test_an_edit_after_signing_is_refused(world):
    package = _bound(world, {**_evidence(), "suite_after": RED})
    package["evidence"]["suite_after"] = _evidence()["suite_after"]
    _refused(_ask(world, package), "changed after it was signed")


@pytest.mark.parametrize("field", ["run", "change"])
def test_an_old_package_shown_again_is_refused(world, field):
    _refused(_ask(world, _bound(world), **{field: "another"}), f"signed for another {field}")


def test_a_package_that_does_not_say_what_it_was_signed_for_is_refused(world):
    _refused(_ask(world, world.package()), "does not say which run and change")


def test_a_signature_from_another_world_is_refused(world):
    other = World()
    _refused(_ask(world, _bound(other)))
    _refused(_ask(world, _bound(world), root_key=other.root_hex), "registry cannot be trusted")


@pytest.mark.parametrize("bad", [
    {"root_key": "AB"}, {"root_key": None}, {"min_version": 0}, {"min_version": "1"}, {"min_version": 10 ** 6}, {"registry_text": ""},
    {"registry_text": None}, {"run": ""}, {"run": None}, {"change": ""}, {"change": 7},
])
def test_nothing_to_check_against_is_insufficient_and_never_an_exception(world, bad):
    _refused(_ask(world, _bound(world), **bad))


@pytest.mark.parametrize("package", [None, [], "x", 7, {}, {"evidence": 1, "signature": 2, "binding": 3}, object()])
def test_something_that_is_no_package_is_insufficient_and_never_an_exception(world, package):
    _refused(_ask(world, package))


def test_an_unforeseen_failure_is_insufficient(world, monkeypatch):
    def broken(*_: object) -> None:
        raise RuntimeError("secret detail")
    monkeypatch.setattr(signed, "open_package", broken)
    verdict = _ask(world, _bound(world))
    _refused(verdict, "RuntimeError")
    assert "secret detail" not in verdict.reasons[0]


def test_it_fits_the_seat_contract_and_the_file_reader_and_the_text_reader_agree(world, tmp_path):
    assert SignedJudge.requires_contract == Judge.requires_contract
    path = _file(tmp_path, "registry.json", world.v1_text)
    assert signed.read_trust(str(path), world.root_hex, 1) == signed.trust_from_text(world.v1_text, world.root_hex, 1)
