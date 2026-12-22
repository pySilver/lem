"""A reason the pull request is not green, made in one place as its key and its text, so that the
two cannot drift apart (`green.found`). The text is what the digest of the owner's standing
approval holds, and he reads it with the experts counted (`green_shown.py`); the key
(`ReasonKey`) says what the reason is: its kind, and its subject where the kind can give more
than one. A key with no text names a cause that the words of another reason already say
(`green_review.py`), so the keys are not one for each text.

For a lowered bar keep one key per entry but one text per file. A test's criterion names the
subject and its command goes among the facts. A must-fix names the review that left it, while
uncovered work can have separate keys for a stale review and the floor.
"""

from typing import Literal

import msgspec

from lem.kernel import files
from lem.records.base import Frozen
from lem.records.landing.propose import ReasonKey

type Kind = Literal[
    "fast",
    "unread",
    "own-checks",
    "not-passed",
    "lowered",
    "untested",
    "base-failure",
    "dropped",
    "unreviewed",
    "uncovered",
    "must-fix",
    "criterion-changed",
    "unapproved",
    "approved-alone",
    "decision",
]


class Reason(Frozen, frozen=True, kw_only=True):
    """One reason the pull request is not green: what it is, and the owner's words for it;
    none when the words of another reason say it, or when it is unknown."""

    key: ReasonKey
    text: str | None


def made(
    kind: Kind,
    text: str | None,
    subject: str | None = None,
    *,
    facts: tuple[object, ...] = (),
) -> Reason:
    """The reason of `kind` about `subject`, in the words `text`, which hold the template of
    `kind` and the `facts` beside it."""
    held = files.digest(msgspec.json.encode(facts))
    key = ReasonKey(kind=kind, subject=subject, facts=held)
    return Reason(key=key, text=text)


def texts(found: tuple[Reason, ...]) -> tuple[str, ...]:
    """The words of each reason that has them, in their order."""
    return tuple(reason.text for reason in found if reason.text is not None)
