"""The one place that prints a command's envelope and gives its exit code.

Standard output is one JSON document: exit 0 done, 1 a refusal, 3 a fault. A wrong call is
Click's own, on standard error with exit 2, and prints no envelope.
"""

import sys
from typing import TYPE_CHECKING

import msgspec

from lem.kernel.envelope import Envelope, Failed, Refused

if TYPE_CHECKING:
    from lem.kernel.errors import Refusal

DONE = 0
REFUSED = 1
FAILED = 3


def exit_code(envelope: Envelope) -> int:
    """The exit of an envelope a leaf returned: 0 when it says ok, 3 for a fault, 1 for a refusal.

    One that says "not ok" with neither is a fault of Lem: the error, raised before anything is
    printed, reaches `lazy.main` as a fault, so the call prints one envelope, Lem's own, and logs
    its traceback.
    """
    if envelope.ok:
        return DONE
    if envelope.fault is not None:
        return FAILED
    if envelope.refusal is not None:
        return REFUSED
    raise ValueError("the command returned ok=false with no fault and no refusal")


def done(outcome: object) -> int:
    """Print the envelope a command returned, with the exit of what it holds, or one around its
    outcome, with exit 0."""
    if isinstance(outcome, Envelope):
        status = exit_code(outcome)
        printed(outcome)
        return status
    if outcome is None:
        printed(Envelope(ok=True))
        return DONE
    encoded = msgspec.json.encode(outcome)
    printed(Envelope(ok=True, outcome=msgspec.Raw(encoded)))
    return DONE


def refused(refusal: Refusal) -> int:
    """Print a refusal with its code, why and fix, and its line for the owner when it has one."""
    said = Refused(code=refusal.code, why=refusal.why, fix=refusal.fix)
    printed(Envelope(ok=False, say=refusal.say, refusal=said))
    return REFUSED


def failed(fault: Failed) -> int:
    """Print a fault: one line for the owner, and where its traceback is."""
    printed(Envelope(ok=False, fault=fault))
    return FAILED


def printed(envelope: Envelope) -> None:
    """Write the envelope as one line of JSON on standard output."""
    text = msgspec.json.encode(envelope).decode()
    sys.stdout.write(f"{text}\n")
    sys.stdout.flush()
