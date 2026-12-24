"""``SignedJudge``: the Judge for a live run in which only signed evidence counts.

Name it to Warden as ``judge.signed_seat:SignedJudge``. It holds no rule of its own: evidence that checks out is decided by
the same ``Judge`` as always (``judge/seat.py``), through the same steps as ``judge decide``.

* ``decide``, the call every Judge seat has, carries evidence nobody signed. The answer is INSUFFICIENT, whatever it says.
* ``decide_signed`` takes a signed package (see ``judge/signed.py``), what to check it against, and the run and change being
  judged. A package that does not check out is INSUFFICIENT, and the reason says why.

What to check against comes from the caller, so in a live run it is Warden that passes on the root key it was given. This
Judge can catch a missing, wrong, old or edited signature; it cannot catch a Warden that was itself taken over.
"""

from __future__ import annotations

import logging

from cns.seat import Evidence, Verdict

from . import signed
from .cli import _decide_input, _not_trusted

log = logging.getLogger(__name__)


class SignedJudge:
    #: The seat contract this Judge was written against, the same as ``Judge``.
    requires_contract = "1"

    def decide(self, evidence: Evidence) -> Verdict:
        log.warning("evidence without a signature, nothing approved")
        return _not_trusted("the evidence is not signed, and this Judge requires signed evidence")

    def decide_signed(self, package: object, registry_text: str, root_key: str, min_version: int, run: str, change: str) -> Verdict:
        """Decide on ``package`` only if it was signed for ``run`` and ``change`` by a key the registry trusts. Never raises."""
        try:
            trust = signed.trust_from_text(registry_text, root_key, min_version)
            expected = signed.Binding(run, change)
        except ValueError as exc:
            return _not_trusted(f"it cannot be checked: {exc}")
        try:
            return _decide_input(package, trust, True, expected)
        except Exception as exc:  # fail closed: whatever went wrong, nothing is approved
            log.warning("signed evidence could not be checked (%s), nothing approved", type(exc).__name__)
            return _not_trusted(f"it could not be checked: {type(exc).__name__}")
