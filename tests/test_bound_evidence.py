"""A signed package that names the run and the change it was signed for (must-have 2, phase 2, the Judge's part).

Without a binding, an honestly signed package from an earlier run checks out for any later one. These tests hold that a
package with a binding is judged only for the run and change the caller names, and that the binding cannot be edited, moved
or taken off. They need SIGNET, like tests/test_signed_evidence.py, whose keys and helpers they use.
"""

import hashlib
import json

import pytest
from conftest import need_signet

need_signet()

from signet.strict import canonical  # noqa: E402
from test_signed_evidence import LABEL, World, _evidence, _file, _refused, _run  # noqa: E402

from judge import cli  # noqa: E402

RUN, CHANGE = "run-0001", "ab" * 32
EXPECT = ("--require-signed", "--expect-run", RUN, "--expect-change", CHANGE)


@pytest.fixture
def world() -> World:
    return World()


def _content(binding: object, evidence: object) -> dict:
    """What is signed: the binding and the SHA-256 of the evidence's canonical bytes, never the evidence itself."""
    return {"binding": binding, "evidence_sha256": hashlib.sha256(canonical(evidence)).hexdigest()}


def _package(w: World, binding: object, evidence: object) -> dict:
    return {"binding": binding, "evidence": evidence, "signature": w.sign(_content(binding, evidence))}


def _bound(w: World, evidence: object = None, **binding: object) -> dict:
    return _package(w, {"run": RUN, "change": CHANGE, **binding}, _evidence() if evidence is None else evidence)


def test_a_package_for_this_run_and_change_is_judged(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, _bound(world), *EXPECT)
    assert code == 0 and out["decision"] == "ACCEPT"


def test_bound_evidence_is_judged_by_the_same_rules_so_signed_harm_is_rejected(world, tmp_path, capsys):
    evidence = _evidence()
    evidence["suite_after"] = {"ran": True, "passed": 10, "failed": 2, "exit_code": 1}
    code, out = _run(tmp_path, capsys, world, _bound(world, evidence), *EXPECT)
    assert code == 1 and out["decision"] == "REJECT"


@pytest.mark.parametrize("field", ["run", "change"])
def test_an_honest_package_from_another_run_or_change_is_refused(world, tmp_path, capsys, field):
    code, out = _run(tmp_path, capsys, world, _bound(world, **{field: "another"}), *EXPECT)
    _refused(code, out, f"signed for another {field}")


@pytest.mark.parametrize("field", ["run", "change"])
def test_a_binding_edited_to_fit_after_signing_is_refused(world, tmp_path, capsys, field):
    package = _bound(world, **{field: "another"})
    package["binding"] = {"run": RUN, "change": CHANGE}
    code, out = _run(tmp_path, capsys, world, package, *EXPECT)
    _refused(code, out, "changed after it was signed")


def test_evidence_changed_after_signing_is_refused(world, tmp_path, capsys):
    package = _bound(world)
    package["evidence"]["suite_after"]["passed"] += 1
    code, out = _run(tmp_path, capsys, world, package, *EXPECT)
    _refused(code, out, "changed after it was signed")


def test_a_binding_added_to_a_package_signed_without_one_is_refused(world, tmp_path, capsys):
    package = {**world.package(), "binding": {"run": RUN, "change": CHANGE}}
    code, out = _run(tmp_path, capsys, world, package, *EXPECT)
    _refused(code, out, "changed after it was signed")


def test_a_binding_taken_off_is_refused_with_or_without_an_expectation(world, tmp_path, capsys):
    package = _bound(world)
    del package["binding"]
    code, out = _run(tmp_path, capsys, world, package, "--require-signed")
    _refused(code, out, "changed after it was signed")
    code, out = _run(tmp_path, capsys, world, package, *EXPECT)
    _refused(code, out, "changed after it was signed")


def test_the_signed_part_passed_off_as_evidence_is_not_judged(world, tmp_path, capsys):
    package = _bound(world)
    inner = _content(package["binding"], package["evidence"])
    code, out = _run(tmp_path, capsys, world, {"evidence": inner, "signature": package["signature"]}, "--require-signed")
    assert code == 1 and out["decision"] == "INSUFFICIENT"


def test_a_package_without_a_binding_is_refused_when_one_is_expected(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, world.package(), *EXPECT)
    _refused(code, out, "does not say which run and change")


def test_plain_evidence_is_refused_when_a_binding_is_expected_even_without_require_signed(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, _evidence(), *EXPECT[1:])
    _refused(code, out, "not signed")


def test_a_package_with_a_binding_is_refused_when_the_caller_names_no_run_or_change(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, _bound(world), "--require-signed")
    _refused(code, out, "does not say which run and change it is judging")


@pytest.mark.parametrize("binding", [
    None, "run-0001", [], {}, {"run": RUN}, {"run": RUN, "change": CHANGE, "extra": "x"}, {"run": RUN, "change": ""},
    {"run": 1, "change": CHANGE}, {"run": [RUN], "change": CHANGE},
])
def test_a_malformed_binding_is_refused_even_when_signed(world, tmp_path, capsys, binding):
    code, out = _run(tmp_path, capsys, world, _package(world, binding, _evidence()), *EXPECT)
    _refused(code, out, "binding")


def test_the_signature_is_over_the_label_the_binding_and_the_digest_of_the_evidence(world):
    package = _bound(world)
    digest = hashlib.sha256(json.dumps(package["evidence"], sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    data = (LABEL + b'{"binding":{"change":"' + CHANGE.encode() + b'","run":"' + RUN.encode()
            + b'"},"evidence_sha256":"' + digest.encode() + b'"}')
    raw = bytes.fromhex(package["signature"])
    world.k["warden1"].public_key().verify(raw[len(b"warden1:"):], data)


def test_what_is_signed_stays_small_however_large_the_evidence_is(world, tmp_path, capsys):
    """SIGNET takes a message of at most 1 MiB, its data written as hex. Evidence that names a few thousand tests is larger."""
    evidence = _evidence()
    evidence["notes"] = ["x" * 100] * 20000
    package = _bound(world, evidence)
    assert len(canonical(evidence)) > 1 << 20 and len(canonical(_content(package["binding"], evidence))) < 1024
    code, out = _run(tmp_path, capsys, world, package, *EXPECT)
    assert code == 0 and out["decision"] == "ACCEPT"


@pytest.mark.parametrize("extra", [
    ("--expect-run", RUN), ("--expect-change", CHANGE), ("--expect-run", "", "--expect-change", CHANGE),
])
def test_half_an_expectation_or_an_empty_one_is_a_usage_error(world, tmp_path, capsys, extra):
    code, _ = _run(tmp_path, capsys, world, _bound(world), *extra)
    assert code == 2


def test_an_expectation_with_no_registry_is_a_usage_error(world, tmp_path, capsys):
    path = _file(tmp_path, "p.json", json.dumps(_bound(world)))
    assert cli.main(["decide", path, "--expect-run", RUN, "--expect-change", CHANGE]) == 2
    assert "need --registry and --root-key" in capsys.readouterr().err
