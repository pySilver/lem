"""The lead's summary of a plan around the plan's question in its Inbox message (criterion 8 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, criterion 12 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): `plan-summary.md` of the task's folder,
which `lem task plan-waits` checked and copied, each line that would open a block of the Inbox
unblocked, so no line of it adds a question or eats Lem's.

Its first paragraph, what the plan builds in the lead's words (`app/tasks/plan_summary.py`,
`FIX`), opens the message above the question, and the rest of it stands under the question. A
summary that opens with no paragraph of prose (a chart, a table, a heading, a fold) stands whole
under the question, and Lem's line of the plan opens the message. A plan whose hold the release
before wrote has no summary, and one line opens the message in its place.

The digest of the summary names it in the plan's wait (`identity`), so that the board's server
replaces the message when the lead's summary changes while the plan waits.
"""

from lem.kernel.files import digest
from lem.model.criteria.unblocked import unblocked

NO_SUMMARY = "This plan waited before Lem asked for a summary: read the attached plan."
PLANNED = (
    "The lead's plan waits for the owner's read: its summary is under the question."
)
# The marks that open a paragraph that is no prose: a code fence, an HTML block, a table and a
# heading.
NOT_PROSE = ("```", "~~~", "<", "|", "#")


def prose(paragraph: str) -> bool:
    """Whether no line of `paragraph` opens with a mark of `NOT_PROSE`."""
    rows = (row.strip() for row in paragraph.splitlines())
    return not any(row.startswith(NOT_PROSE) for row in rows)


def shown(summary: str | None) -> tuple[str, str | None]:
    """The lead's summary `summary` as the message shows it: the lines above the question, and
    the rest under it (None when nothing is left); the line in its place for a plan that waited
    with none."""
    if summary is None or not summary.strip():
        return NO_SUMMARY, None
    text = unblocked(summary.strip("\n"))
    first, _, rest = text.partition("\n\n")
    if not prose(first):
        return PLANNED, text
    return first, rest.strip("\n") or None


def identity(summary: str | None) -> str | None:
    """The digest of the lead's summary `summary` as read from its file; None for a plan with
    none."""
    return None if summary is None else digest(summary.encode())
