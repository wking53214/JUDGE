"""Signed evidence (0.21.0): the Judge reads a package signed with SIGNET's keys and refuses anything it cannot trust.

Every refusal is INSUFFICIENT with exit 1 (nothing is approved); a signed package that checks out is judged by the same
rules as plain evidence, so signed harm is still REJECT. These tests build a real SIGNET key registry and sign real bytes;
they need SIGNET (extra "signed"). CI's signed job sets JUDGE_REQUIRE_SIGNET=1, so a missing SIGNET there is a failure.
"""

import copy
import json
import sys
from pathlib import Path

import pytest
from conftest import need_signet

need_signet()

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: E402
from signet.names import CHECKPOINT_LABEL, LOG_PURPOSE, REGISTRY_LABEL, REGISTRY_PURPOSE  # noqa: E402
from signet.registry import load_registry, next_body, public_key_hex, sign_registry  # noqa: E402
from signet.strict import canonical  # noqa: E402

from judge import cli, signed  # noqa: E402

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "accept.json"
LABEL = b"warden-evidence-signature/1\n"
OTHER = "stack-other-thing"
OTHER_LABEL = b"stack-other-thing-signature/1\n"
PURPOSES = {signed.PURPOSE: LABEL, OTHER: OTHER_LABEL, REGISTRY_PURPOSE: REGISTRY_LABEL, LOG_PURPOSE: CHECKPOINT_LABEL}


class World:
    """Fresh keys and a version 1 registry that trusts `warden1` for evidence and `other1` for another purpose."""

    def __init__(self) -> None:
        self.k = {n: Ed25519PrivateKey.generate() for n in ("root", "warden1", "warden2", "other1", "log", "stranger")}
        self.root_hex = public_key_hex(self.k["root"])
        current = {REGISTRY_PURPOSE: ("root", self.root_hex), signed.PURPOSE: ("warden1", public_key_hex(self.k["warden1"])),
                   OTHER: ("other1", public_key_hex(self.k["other1"])), LOG_PURPOSE: ("log", public_key_hex(self.k["log"]))}
        self.v1_text = sign_registry(next_body(None, PURPOSES, current), self.k["root"], "root")
        self.v1 = load_registry(self.v1_text, self.root_hex)

    def next_text(self, current: dict, revoke: tuple = ()) -> str:
        return sign_registry(next_body(self.v1, {}, current, revoke=revoke), self.k["root"], "root")

    def sign(self, evidence: object, key: str = "warden1", key_id: str | None = None, label: bytes = LABEL) -> str:
        return ((key_id or key).encode() + b":" + self.k[key].sign(label + canonical(evidence))).hex()

    def package(self, evidence: object = None, **kw: object) -> dict:
        evidence = _evidence() if evidence is None else evidence
        return {"evidence": evidence, "signature": self.sign(evidence, **kw)}  # type: ignore[arg-type]


def _evidence() -> dict:
    return copy.deepcopy(json.loads(EXAMPLE.read_text(encoding="utf-8")))


@pytest.fixture
def world() -> World:
    return World()


def _file(tmp_path: Path, name: str, content: object) -> str:
    path = tmp_path / name
    path.write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")
    return str(path)


def _run(tmp_path: Path, capsys, w: World, package: object, *extra: str, registry: str | None = None, root: str | None = None):
    argv = ["decide", _file(tmp_path, "package.json", package)]
    if registry != "":
        argv += ["--registry", _file(tmp_path, "registry.json", registry if registry is not None else w.v1_text),
                 "--root-key", root or w.root_hex]
    code = cli.main([*argv, *extra])
    return code, json.loads(capsys.readouterr().out or "{}")


def _refused(code: int, out: dict, *words: str) -> None:
    assert code == 1 and out["decision"] == "INSUFFICIENT", out
    text = " ".join(out["reasons"])
    assert "cannot be trusted" in text
    for word in words:
        assert word in text, (word, text)


# ---- what is accepted ------------------------------------------------------------------------------------------------


def test_a_package_signed_by_the_listed_key_is_judged_and_accepted(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, world.package(), "--require-signed")
    assert code == 0 and out["decision"] == "ACCEPT"


def test_a_signed_package_is_still_judged_by_the_same_rules_so_signed_harm_is_rejected(world, tmp_path, capsys):
    evidence = _evidence()
    evidence["suite_after"] = {"ran": True, "passed": 10, "failed": 2, "exit_code": 1}
    code, out = _run(tmp_path, capsys, world, world.package(evidence), "--require-signed")
    assert code == 1 and out["decision"] == "REJECT"


def test_a_signed_package_with_unreadable_evidence_is_insufficient_not_a_crash(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, world.package({"nonsense": 1}), "--require-signed")
    assert code == 1 and out["decision"] == "INSUFFICIENT" and "could not be judged" in " ".join(out["reasons"])


def test_the_signature_covers_the_evidence_bytes_not_the_file_layout(world, tmp_path, capsys):
    package = world.package()
    reordered = {"signature": package["signature"], "evidence": dict(reversed(list(package["evidence"].items())))}
    path = tmp_path / "spaced.json"
    path.write_text(json.dumps(reordered, indent=7), encoding="utf-8")
    code = cli.main(["decide", str(path), "--registry", _file(tmp_path, "r.json", world.v1_text), "--root-key", world.root_hex,
                     "--require-signed"])
    assert code == 0 and json.loads(capsys.readouterr().out)["decision"] == "ACCEPT"


def test_a_key_that_was_rotated_out_still_verifies_what_it_signed(world, tmp_path, capsys):
    text = world.next_text({signed.PURPOSE: ("warden2", public_key_hex(world.k["warden2"]))})
    assert load_registry(text, world.root_hex).entry("warden1").status == "verify-only"
    code, out = _run(tmp_path, capsys, world, world.package(key="warden1"), "--require-signed", registry=text)
    assert code == 0 and out["decision"] == "ACCEPT"


def test_plain_evidence_without_the_flag_is_judged_as_before(world, tmp_path, capsys):
    code = cli.main(["decide", str(EXAMPLE)])
    assert code == 0 and json.loads(capsys.readouterr().out)["decision"] == "ACCEPT"


def test_plain_evidence_with_a_registry_but_without_the_flag_is_still_judged(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, _evidence())
    assert code == 0 and out["decision"] == "ACCEPT"


# ---- what is refused -------------------------------------------------------------------------------------------------


def test_plain_evidence_is_refused_when_signatures_are_required(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, _evidence(), "--require-signed")
    _refused(code, out, "not signed")


def test_a_signed_package_with_no_registry_is_refused(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, world.package(), registry="")
    _refused(code, out, "no key registry")


def test_evidence_changed_after_signing_is_refused(world, tmp_path, capsys):
    package = world.package()
    package["evidence"]["suite_after"]["passed"] += 1
    code, out = _run(tmp_path, capsys, world, package, "--require-signed")
    _refused(code, out, "changed after it was signed")


def test_a_signature_copied_onto_other_evidence_is_refused(world, tmp_path, capsys):
    other = _evidence()
    other["suite_after"]["passed"] += 5
    package = {"evidence": other, "signature": world.package()["signature"]}
    code, out = _run(tmp_path, capsys, world, package, "--require-signed")
    _refused(code, out, "changed after it was signed")


def test_a_key_the_registry_does_not_list_is_refused(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, world.package(key="stranger"), "--require-signed")
    _refused(code, out, "does not list")


def test_a_listed_key_for_another_purpose_is_refused(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, world.package(key="other1"), "--require-signed")
    _refused(code, out, "not for signing evidence")


def test_a_key_listed_for_evidence_but_claiming_another_name_is_refused(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, world.package(key="warden1", key_id="other1"), "--require-signed")
    _refused(code, out)


def test_a_revoked_key_is_refused(world, tmp_path, capsys):
    text = world.next_text({signed.PURPOSE: ("warden2", public_key_hex(world.k["warden2"]))}, revoke=("warden1",))
    code, out = _run(tmp_path, capsys, world, world.package(key="warden1"), "--require-signed", registry=text)
    _refused(code, out, "revoked")


def test_a_signature_made_under_another_label_is_refused(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, world.package(label=OTHER_LABEL), "--require-signed")
    _refused(code, out, "does not check out")


def test_a_signature_made_over_no_label_is_refused(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, world.package(label=b""), "--require-signed")
    _refused(code, out, "does not check out")


def test_a_registry_under_a_different_root_is_refused(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, world.package(), "--require-signed", root=public_key_hex(world.k["stranger"]))
    _refused(code, out, "key registry cannot be trusted")


def test_a_registry_older_than_the_version_the_caller_accepted_is_refused(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, world.package(), "--require-signed", "--registry-min-version", "2")
    _refused(code, out, "older than version 2")


def test_a_registry_that_does_not_list_the_purpose_is_refused(world, tmp_path, capsys):
    other = {REGISTRY_PURPOSE: ("root", world.root_hex), OTHER: ("other1", public_key_hex(world.k["other1"]))}
    text = sign_registry(next_body(None, {OTHER: OTHER_LABEL, REGISTRY_PURPOSE: REGISTRY_LABEL}, other), world.k["root"], "root")
    code, out = _run(tmp_path, capsys, world, world.package(), "--require-signed", registry=text)
    _refused(code, out, "does not list the purpose")


def test_an_edited_registry_is_refused(world, tmp_path, capsys):
    doc = json.loads(world.v1_text)
    doc["registry"]["keys"][0]["status"] = "current"
    doc["registry"]["version"] = 9
    code, out = _run(tmp_path, capsys, world, world.package(), "--require-signed", registry=json.dumps(doc))
    _refused(code, out, "key registry cannot be trusted")


def test_a_registry_that_is_not_json_is_refused(world, tmp_path, capsys):
    code, out = _run(tmp_path, capsys, world, world.package(), "--require-signed", registry="not json at all")
    _refused(code, out, "key registry")


@pytest.mark.parametrize("bad", [
    "", "XYZ", "ab" * 10 + "0", "AB" * 40, None, 12, ["ab"], {"a": 1}, True,
])
def test_a_signature_that_is_not_lowercase_hex_text_is_refused(world, tmp_path, capsys, bad):
    package = {"evidence": _evidence(), "signature": bad}
    code, out = _run(tmp_path, capsys, world, package, "--require-signed")
    _refused(code, out)


def test_an_uppercase_copy_of_a_good_signature_is_refused(world, tmp_path, capsys):
    package = world.package()
    package["signature"] = package["signature"].upper()
    code, out = _run(tmp_path, capsys, world, package, "--require-signed")
    _refused(code, out, "lowercase")


def test_a_signature_with_no_key_id_or_a_short_body_is_refused(world, tmp_path, capsys):
    for bad in (("warden1:" + "00" * 10).encode().hex(), ("00" * 64), (":" + "00" * 64).encode().hex()):
        code, out = _run(tmp_path, capsys, world, {"evidence": _evidence(), "signature": bad}, "--require-signed")
        _refused(code, out)


@pytest.mark.parametrize("shape", [
    lambda p: {**p, "extra": 1},
    lambda p: {"evidence": p["evidence"]},
    lambda p: {"signature": p["signature"]},
])
def test_a_package_with_extra_or_missing_fields_is_not_treated_as_signed(world, tmp_path, capsys, shape):
    package = shape(world.package())
    code, out = _run(tmp_path, capsys, world, package, "--require-signed")
    assert code == 1 and out["decision"] == "INSUFFICIENT"


def test_an_object_that_only_looks_signed_cannot_smuggle_unsigned_evidence(world, tmp_path, capsys):
    package = {**world.package(), "target": "elsewhere"}
    code, out = _run(tmp_path, capsys, world, package, "--require-signed")
    assert code == 1 and out["decision"] == "INSUFFICIENT"


def test_a_repeated_key_in_the_package_is_unusable_not_silently_resolved(world, tmp_path, capsys):
    good = json.dumps(world.package())
    doubled = good[:-1] + ', "signature": "00"}'
    path = tmp_path / "doubled.json"
    path.write_text(doubled, encoding="utf-8")
    code = cli.main(["decide", str(path), "--registry", _file(tmp_path, "r.json", world.v1_text), "--root-key", world.root_hex])
    assert code == 2 and capsys.readouterr().out == ""


def test_evidence_the_strict_format_cannot_carry_is_refused_not_guessed_at(world, tmp_path, capsys):
    package = {"evidence": {"x": 1.5}, "signature": world.package()["signature"]}
    code, out = _run(tmp_path, capsys, world, package, "--require-signed")
    _refused(code, out)


def test_without_signet_installed_a_signed_package_is_refused_with_the_reason(world, monkeypatch, tmp_path, capsys):
    for name in ("signet.registry", "signet.strict", "signet.verify"):
        monkeypatch.setitem(sys.modules, name, None)
    code, out = _run(tmp_path, capsys, world, world.package(), "--require-signed")
    _refused(code, out, "SIGNET is not installed", "judge[signed]")


# ---- the command line ------------------------------------------------------------------------------------------------


def test_a_registry_without_a_root_key_is_a_usage_error(world, tmp_path, capsys):
    code = cli.main(["decide", str(EXAMPLE), "--registry", _file(tmp_path, "r.json", world.v1_text)])
    assert code == 2 and "go together" in capsys.readouterr().err


def test_a_root_key_without_a_registry_is_a_usage_error(world, capsys):
    assert cli.main(["decide", str(EXAMPLE), "--root-key", world.root_hex]) == 2


def test_requiring_signatures_with_nothing_to_check_them_against_is_a_usage_error(capsys):
    assert cli.main(["decide", str(EXAMPLE), "--require-signed"]) == 2
    assert "--require-signed needs" in capsys.readouterr().err


@pytest.mark.parametrize("root", ["", "ab", "AB" * 32, "zz" * 32, "ab" * 33])
def test_a_root_key_that_is_not_64_lowercase_hex_characters_is_a_usage_error(world, tmp_path, capsys, root):
    code = cli.main(["decide", str(EXAMPLE), "--registry", _file(tmp_path, "r.json", world.v1_text), "--root-key", root])
    assert code == 2


@pytest.mark.parametrize("version", ["0", "-1", "one", "1.5"])
def test_a_lowest_registry_version_that_is_not_a_whole_number_of_one_or_more_is_a_usage_error(world, tmp_path, capsys, version):
    code = cli.main(["decide", str(EXAMPLE), "--registry", _file(tmp_path, "r.json", world.v1_text), "--root-key", world.root_hex,
                     "--registry-min-version", version])
    assert code == 2


def test_a_registry_file_that_is_not_there_is_a_usage_error(world, tmp_path, capsys):
    code = cli.main(["decide", str(EXAMPLE), "--registry", str(tmp_path / "nope.json"), "--root-key", world.root_hex])
    assert code == 2 and "cannot use the key registry" in capsys.readouterr().err


# ---- the optional dependency and its CI parity -----------------------------------------------------------------------


def test_the_judge_still_needs_only_cns_at_run_time_and_signet_is_a_pinned_optional_extra():
    import re
    import tomllib

    root = Path(__file__).resolve().parent.parent
    project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert [re.split(r"[ @=<>]", d)[0] for d in project["dependencies"]] == ["cns"]
    extra = project["optional-dependencies"]["signed"]
    pin = r"signet @ git\+https://github\.com/wking53214/SIGNET\.git@[0-9a-f]{40}"
    assert len(extra) == 1 and re.fullmatch(pin, extra[0])
    assert "judge[test,warden,signed,lint]" in project["optional-dependencies"]["dev"]


def test_ci_runs_the_signed_tests_with_signet_required():
    text = (Path(__file__).resolve().parent.parent / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
    assert 'JUDGE_REQUIRE_SIGNET: "1"' in text
    assert 'pip install -e ".[test,signed]"' in text
