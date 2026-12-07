"""The lead's summary of a plan under the plan's question in its Inbox message (criterion 8 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`): `plan-summary.md` of the task's
folder, which `lem task plan-waits` checked and copied, each line that would open a block of the
Inbox unblocked, so no line of it adds a question or eats Lem's. A plan whose hold the release
before wrote has no summary, and one line stands in its place.

The digest of the summary names it in the plan's wait (`identity`), so that the board's server
replaces the message when the lead's summary changes while the plan waits.
"""

from lem.kernel.files import digest
from lem.model.criteria.unblocked import unblocked

NO_SUMMARY = "This plan waited before Lem asked for a summary: read the attached plan."


def shown(summary: str | None) -> str:
    """The lead's summary `summary` as the message shows it; the line in its place for a plan
    that waited with none."""
    if summary is None or not summary.strip():
        return NO_SUMMARY
    return unblocked(summary.strip("\n"))


def identity(summary: str | None) -> str | None:
    """The digest of the lead's summary `summary` as read from its file; None for a plan with
    none."""
    return None if summary is None else digest(summary.encode())
