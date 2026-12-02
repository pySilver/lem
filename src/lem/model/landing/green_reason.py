"""A reason the pull request is not green, made in one place as its key and its text, so that
the two cannot drift apart (`green.found`). The text is what the owner reads, word for word as
before, and what the digest of his standing approval holds; the key (`ReasonKey`) says what the
reason is: its kind, and its subject where the kind can give more than one.

The kinds, each the rule that gives it, and its subject:

- `fast`: a careful task on the fast track (`green.fast`); none.
- `unread`: the personas' read of the criteria went unanswered twice (`green.unread`); none.
- `own-checks`: the branch brought the checks (`green_checks.own`); none.
- `not-passed`: the checks did not pass, or did not run (`green_checks.checks`); none.
- `lowered`: a lowered bar whose reason the review does not hold; the file's path.
- `untested`: a criterion's test nobody saw fail on the base and pass on the tip; its number.
- `silent-review`: the review was started twice and no source answered (`green.review`); none.
- `no-review`: no review read the change; none.
- `uncovered`: the review does not cover the change as it is now (`green.uncovered`); none,
  and unproven when the review also left a must-fix, which its text names by count.
- `must-fix`: the review left a must-fix; none, and always unproven: the review keeps a count
  of them only, so the record cannot tell one must-fix from another.
- `criterion-changed`: a criterion changed during the build (`green.changed`); the id of the
  change.
- `unapproved`: nobody approved the criteria (`green_owner.approval`); none.
- `approved-alone`: the newest approval was made without the owner; its number.
- `decision`: a decision of his taken without him (`green_owner.decisions`); its id.
"""

from typing import Literal

from lem.records.base import Frozen
from lem.records.landing.propose import ReasonKey

type Kind = Literal[
    "fast",
    "unread",
    "own-checks",
    "not-passed",
    "lowered",
    "untested",
    "silent-review",
    "no-review",
    "uncovered",
    "must-fix",
    "criterion-changed",
    "unapproved",
    "approved-alone",
    "decision",
]


class Reason(Frozen, frozen=True, kw_only=True):
    """One reason the pull request is not green: what it is, and the owner's words for it."""

    key: ReasonKey
    text: str


def made(
    kind: Kind, text: str, subject: str | None = None, *, unproven: bool = False
) -> Reason:
    """The reason of `kind` about `subject`, in the words `text`."""
    return Reason(
        key=ReasonKey(kind=kind, subject=subject, unproven=unproven), text=text
    )


def texts(found: tuple[Reason, ...]) -> tuple[str, ...]:
    """The words of each reason, in their order."""
    return tuple(reason.text for reason in found)
