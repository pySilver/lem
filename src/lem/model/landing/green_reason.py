"""A reason the pull request is not green, made in one place as its key and its text, so that
the two cannot drift apart (`green.found`). The text is what the owner reads, word for word as
before, and what the digest of his standing approval holds; the key (`ReasonKey`) says what the
reason is: its kind, and its subject where the kind can give more than one. A key with no text
names a cause that the words of another reason already say (`green_review.py`), so the keys are
not one for each text.

The kinds, each the rule that gives it, and its subject:

- `fast`: a careful task on the fast track (`green.fast`); none.
- `unread`: the personas' read of the criteria went unanswered twice (`green.unread`); none.
- `own-checks`: the branch brought the checks (`green_checks.own`); none.
- `not-passed`: the checks did not pass, or did not run (`green_checks.checks`); none.
- `lowered`: a lowered bar whose reason the newest answered review does not hold
  (`bar.reasons`); the file's path, with what the review says it is among its facts. One key
  for each such bar, and one text for each file: the first key of a file carries it.
- `untested`: a criterion's test nobody saw fail on the base and pass on the tip; its number.
- `base-failure`: a test of the proof the review took no proof from (its failure on the base
  does not show the change's absence, or its branch output shows that it did not run), or gave
  no verdict on (`green_proof.reasons`); its criterion's number, with its command among its
  facts.
- `dropped`: a criterion's test that Lem named as broken by the base whose command is no
  longer on its criterion's test lines, save one the newest review named out of reach
  (`green_checks.dropped`); its criterion's number, with
  its command among its facts.
- `unreviewed`: no answer covers the review now due (`green_review.review`); none.
- `must-fix`: the review left a must-fix; the review that left it (`green_review.identity`):
  the key names the review, not each must-fix it keeps (`Reviewed.must`), so a must-fix is told
  by its review.
- `uncovered`: the review does not cover the change as it is now; `stale` or `floor`. A read
  with no world gives none (`green_review.uncovered`).
- `criterion-changed`: a criterion changed during the build (`green.changed`); the id of the
  change.
- `unapproved`: nobody approved the criteria (`green_owner.approval`); none.
- `approved-alone`: the newest approval was made without the owner; its number.
- `decision`: a decision of his taken without him (`green_owner.decisions`); its id.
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
