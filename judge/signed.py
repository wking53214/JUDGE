"""Signed evidence: read a package, check its signature against a key registry, and hand back the evidence or the reason not to.

A signed package is one JSON object with exactly two fields:

    {"evidence": {...the evidence, as ``judge decide`` reads it...}, "signature": "<lowercase hex>"}

The signature is SIGNET's envelope (the key id, a colon, 64 bytes of Ed25519 signature), written as lowercase hex, and it
is made over the purpose's label followed by the canonical bytes of the ``evidence`` object (sorted keys, no spaces,
ASCII only). The purpose is ``warden-evidence``. The key registry names its label and the keys it trusts.

A package may also say what it was signed for, in a third field, ``binding``:

    {"binding": {"run": "...", "change": "..."}, "evidence": {...}, "signature": "<lowercase hex>"}

The signature is then over the label followed by the canonical bytes of ``{"binding": ..., "evidence_sha256": "<hex>"}``, where the
digest is the SHA-256 of the evidence's canonical bytes, so neither part can be edited, moved to the other's place or taken off.
The digest is signed and not the evidence because SIGNET takes at most 1 MiB in one message, and evidence can be larger.
``run`` and ``change`` are text the signer chose; the caller says which run and change it is judging (``Binding``), and both must
be the same text.

The check passes only when every one of these holds, and each failure is a reason, never an exception:

* SIGNET is installed (it is an optional extra, ``judge[signed]``; without it nothing signed can be checked);
* the registry file is signed by the root key the caller pinned, is not older than the version the caller last accepted,
  and lists the purpose;
* the signature is lowercase hex of the right shape, from a key the registry lists for this purpose and has not revoked;
* the signature is over exactly the evidence in the package (and its binding, if it has one), so any later change fails;
* the binding matches what the caller expects. A caller that names a run and change refuses a package without a binding, and a
  package with a binding is refused when the caller names none: a binding nobody compares protects nothing.

This module only reads and checks. It never signs, never holds a key, never decides: the Judge's rules run afterwards, on
evidence that passed. A signature says who made these exact bytes and that they were not changed since. It does not say
the evidence is true or complete. Only a binding ties the evidence to a run and a change (see README, "Signed evidence").
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

#: The one purpose Judge accepts evidence signatures for. The registry must list it, with its label.
PURPOSE = "warden-evidence"

_FIELDS = frozenset({"evidence", "signature"})
_BOUND_FIELDS = _FIELDS | {"binding"}
_LOWER_HEX = re.compile(r"(?:[0-9a-f]{2})+")


@dataclass(frozen=True)
class Trust:
    """What the caller pins: the registry file's text, the root public key (64 lowercase hex) and the lowest registry version
    it will accept. The Judge remembers nothing between runs, so the caller must pass the highest version it has accepted."""

    registry_text: str
    root_key: str
    min_version: int = 1


@dataclass(frozen=True)
class Binding:
    """The run and the change a package was signed for, or the ones the caller is judging. Both are non-empty text."""

    run: str
    change: str

    def __post_init__(self) -> None:
        if not all(type(v) is str and v for v in (self.run, self.change)):
            raise ValueError("a binding names a run and a change, each as text that is not empty")


def is_package(data: object) -> bool:
    """True when ``data`` is an object with exactly ``evidence`` and ``signature``, or those two and ``binding``."""
    return isinstance(data, dict) and set(data) in (_FIELDS, _BOUND_FIELDS)


def _binding_problem(data: dict, expected: Binding | None) -> str | None:
    """Why the package's binding does not fit what the caller expects, or None. Says nothing about the signature."""
    if "binding" not in data:
        return None if expected is None else "the package does not say which run and change it was signed for, and this run requires it"
    value = data["binding"]
    if not isinstance(value, dict) or set(value) != {"run", "change"}:
        return "the package's binding is not an object with exactly the fields run and change"
    try:
        found = Binding(value["run"], value["change"])
    except ValueError as exc:
        return f"the package's binding cannot be read: {exc}"
    if expected is None:
        return "the package was signed for one run and change, and the caller does not say which run and change it is judging"
    for name in ("run", "change"):
        if getattr(found, name) != getattr(expected, name):
            return f"the package was signed for another {name} than the one being judged"
    return None


def open_package(data: object, trust: Trust | None, expected: Binding | None = None) -> tuple[object | None, str | None]:
    """``(evidence, None)`` when the package checks out, else ``(None, reason)``. The reason is one plain sentence.

    ``expected`` is the run and change the caller is judging. The binding is compared only after the signature has checked out,
    so a mismatch reported here is what the signer really wrote."""
    if not is_package(data):
        return None, "the input is not a signed package (an object with the fields evidence and signature, and optionally binding)"
    assert isinstance(data, dict)
    if trust is None:
        return None, "signed evidence was given but no key registry and pinned root key to check it against"
    try:
        from signet.registry import Registry, RegistryError, load_registry, split_signature
        from signet.strict import canonical
        from signet.verify import verifier
    except ImportError:
        return None, "signatures cannot be checked because SIGNET is not installed (install judge[signed])"
    try:
        registry: Registry = load_registry(trust.registry_text, trust.root_key, min_version=trust.min_version)
    except RegistryError as exc:
        return None, f"the key registry cannot be trusted: {exc}"
    except Exception as exc:  # fail closed: whatever went wrong, nothing is approved
        return None, f"the key registry could not be read ({type(exc).__name__})"
    if PURPOSE not in registry.purposes:
        return None, f"the key registry does not list the purpose {PURPOSE!r}, so no key is trusted to sign evidence"
    signature = data["signature"]
    if type(signature) is not str or not _LOWER_HEX.fullmatch(signature):
        return None, "the signature is not lowercase hexadecimal text"
    try:
        envelope = bytes.fromhex(signature)
        key_id, _ = split_signature(envelope)
    except ValueError:
        return None, "the signature is not a key id, a colon and 64 bytes of signature"
    entry = registry.entry(key_id)
    if entry is None:
        return None, f"the evidence was signed by the key {key_id!r}, which the key registry does not list"
    if entry.purpose != PURPOSE:
        return None, f"the key {key_id!r} is listed for the purpose {entry.purpose!r}, not for signing evidence"
    if entry.status == "revoked":
        return None, f"the key {key_id!r} has been revoked, so what it signed is not trusted"
    try:
        content: bytes = canonical(data["evidence"])
        if "binding" in data:
            content = canonical({"binding": data["binding"], "evidence_sha256": hashlib.sha256(content).hexdigest()})
        signed_bytes: bytes = registry.purposes[PURPOSE] + content
        valid = verifier(registry, PURPOSE)(signed_bytes, envelope)
    except Exception as exc:  # fail closed
        return None, f"the signature could not be checked ({type(exc).__name__})"
    if not valid:
        return None, (f"the signature by {key_id!r} does not check out against this evidence: it was changed after it was signed, "
                      "or signed over something else")
    problem = _binding_problem(data, expected)
    if problem is not None:
        return None, problem
    return data["evidence"], None


def trust_from_text(registry_text: str, root_key: str, min_version: int) -> Trust:
    """Build ``Trust`` from the registry file's text. Raises ValueError for a value that cannot be used."""
    if not isinstance(root_key, str) or not re.fullmatch(r"[0-9a-f]{64}", root_key):
        raise ValueError("the pinned root key must be 64 lowercase hexadecimal characters")
    if type(min_version) is not int or min_version < 1:
        raise ValueError("the lowest accepted registry version must be a whole number of at least 1")
    return Trust(registry_text, root_key, min_version)


def read_trust(registry_path: str, root_key: str, min_version: int) -> Trust:
    """Build ``Trust`` from a registry file path. Raises OSError or ValueError for a file or value that cannot be used."""
    trust_from_text("", root_key, min_version)  # a value that cannot be used is reported before the file is read
    return trust_from_text(Path(registry_path).read_text(encoding="utf-8"), root_key, min_version)

