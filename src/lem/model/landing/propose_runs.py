"""What the pull request's text says about where its checks ran, read again at each write of the
text from what does not change: origin's base as the text is written, the journal's red runs
after the owner's approval that stands, and the commits of the tip after each of them, which only
git shows (`app/landing/runs_seen.py` reads them; `runs_said.py` writes the lines).

No record ties a red run to its fix: a red run is a `CheckEnd` of the journal, and what came
after it is the commits of the tip now that its tip lacks, so a rebase after the fix names the
commits as the tip holds them, and a later write gives the same account.
"""

from typing import TYPE_CHECKING

from lem.model.landing import merge_approval_given
from lem.records.base import Frozen, Sha
from lem.records.journal.landing import CheckEnd

if TYPE_CHECKING:
    from lem.records.record import Record

# The ends of a run that a builder repairs.
RED = frozenset(("red", "refused"))
# The length of a commit's sha as a line of the text names it.
SHORT = 9


class Later(Frozen, frozen=True, kw_only=True):
    """A commit of the tip after a red run: its sha and its subject."""

    sha: Sha
    subject: str

    @property
    def line(self) -> str:
        """The commit as the text names it: its short sha and its subject."""
        return " ".join((self.sha[:SHORT], self.subject))


class AfterRed(Frozen, frozen=True, kw_only=True):
    """The commits of the tip after the red run on `tip`, oldest first; None when git does not
    know that tip."""

    tip: Sha
    commits: tuple[Later, ...] | None = None


class Runs(Frozen, frozen=True, kw_only=True):
    """The base branch's name, origin's base as the text is written, and the commits after
    each red run since the owner's approval that stands."""

    base: str = ""
    origin: Sha | None = None
    after: tuple[AfterRed, ...] = ()

    def of(self, tip: Sha | None) -> AfterRed | None:
        """The commits after the red run on `tip`, as read; None when none were read."""
        return next((found for found in self.after if found.tip == tip), None)


def red_ends(record: Record) -> tuple[CheckEnd, ...]:
    """The journal's red runs after the owner's approval that stands, oldest first."""
    landing = record.landing
    standing = merge_approval_given.given(landing) if landing else None
    if standing is None:
        return ()
    return tuple(
        entry
        for entry in record.journal
        if isinstance(entry, CheckEnd)
        and entry.outcome in RED
        and entry.at > standing.at
    )
