"""Signed evidence: read a package, check its signature against a key registry, and hand back the evidence or the reason not to.

A signed package is one JSON object with exactly two fields:

    {"evidence": {...the evidence, as ``judge decide`` reads it...}, "signature": "<lowercase hex>"}

The signature is SIGNET's envelope (the key id, a colon, 64 bytes of Ed25519 signature), written as lowercase hex, and it
is made over the purpose's label followed by the canonical bytes of the ``evidence`` object (sorted keys, no spaces,
ASCII only). The purpose is ``warden-evidence``. The key registry names its label and the keys it trusts.

The check passes only when every one of these holds, and each failure is a reason, never an exception:

* SIGNET is installed (it is an optional extra, ``judge[signed]``; without it nothing signed can be checked);
* the registry file is signed by the root key the caller pinned, is not older than the version the caller last accepted,
  and lists the purpose;
* the signature is lowercase hex of the right shape, from a key the registry lists for this purpose and has not revoked;
* the signature is over exactly the evidence in the package, so any later change to it fails.

This module only reads and checks. It never signs, never holds a key, never decides: the Judge's rules run afterwards, on
evidence that passed. A signature says who made these exact bytes and that they were not changed since. It does not say
the evidence is true or complete, and it does not tie the evidence to the change being judged (see README, "Signed evidence").
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

#: The one purpose Judge accepts evidence signatures for. The registry must list it, with its label.
PURPOSE = "warden-evidence"

_FIELDS = frozenset({"evidence", "signature"})
_LOWER_HEX = re.compile(r"(?:[0-9a-f]{2})+")


@dataclass(frozen=True)
class Trust:
    """What the caller pins: the registry file's text, the root public key (64 lowercase hex) and the lowest registry version
    it will accept. The Judge remembers nothing between runs, so the caller must pass the highest version it has accepted."""

    registry_text: str
    root_key: str
    min_version: int = 1


def is_package(data: object) -> bool:
    """True when ``data`` has the shape of a signed package: an object with exactly ``evidence`` and ``signature``."""
    return isinstance(data, dict) and set(data) == _FIELDS


def open_package(data: object, trust: Trust | None) -> tuple[object | None, str | None]:
    """``(evidence, None)`` when the package checks out, else ``(None, reason)``. The reason is one plain sentence."""
    if not is_package(data):
        return None, "the input is not a signed package (an object with exactly the fields evidence and signature)"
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
        signed_bytes: bytes = registry.purposes[PURPOSE] + canonical(data["evidence"])
        valid = verifier(registry, PURPOSE)(signed_bytes, envelope)
    except Exception as exc:  # fail closed
        return None, f"the signature could not be checked ({type(exc).__name__})"
    if not valid:
        return None, (f"the signature by {key_id!r} does not check out against this evidence: it was changed after it was signed, "
                      "or signed over something else")
    return data["evidence"], None


def read_trust(registry_path: str, root_key: str, min_version: int) -> Trust:
    """Build ``Trust`` from a registry file path. Raises OSError or ValueError for a file or value that cannot be used."""
    if not isinstance(root_key, str) or not re.fullmatch(r"[0-9a-f]{64}", root_key):
        raise ValueError("the pinned root key must be 64 lowercase hexadecimal characters")
    if type(min_version) is not int or min_version < 1:
        raise ValueError("the lowest accepted registry version must be a whole number of at least 1")
    return Trust(Path(registry_path).read_text(encoding="utf-8"), root_key, min_version)

