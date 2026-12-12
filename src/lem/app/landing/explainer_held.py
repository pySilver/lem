"""The check of `lem land explainer --made` that the owner's merge page holds the lines Lem gives
it word for word (`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`, criterion 2;
`docs/plans/2026-12-12-explainers-for-criteria-and-merge-only.md`, criterion 9): the verdict,
green or `Not green:` with each reason, and the checks line, as `explainer_given.py` builds them
from the record now and the reasons that keep the pull request from green now; and each decision
of the record now that the owner did not take, by its line in the pull request
(`pr_decisions.taken_lines`). Each must be in both drafts, the Markdown version and the page as a
person sees it (`model/landing/page_seen.py`). The owner's own decisions are not held. Drafts
that leave one out are refused before any write, with each line and the draft that lacks it: as
`explainer-verdict` when a line of the verdict or the checks line is left out, else as
`explainer-decisions`. With no drafts nothing is read here.
"""

from typing import TYPE_CHECKING

from lem.app.landing import explainer_given, pr_decisions
from lem.app.tasks import explainer_draft
from lem.kernel.errors import Refusal
from lem.model.landing import page_seen

if TYPE_CHECKING:
    from lem.app.landing.explainer_made import Drafts
    from lem.model.decisions.experts import OneLab
    from lem.records.decisions import Taken
    from lem.records.record import Record

CODE = "explainer-decisions"
VERDICT_CODE = "explainer-verdict"
LACKS = "decision {0} ({1}) is not in {2}"
UNHELD = '"{0}" is not in {1}'
VERDICT_LEFT = "the drafts leave out lines of the verdict or the checks: {0}"
DECISIONS_LEFT = "the drafts leave out decisions taken for the owner: {0}"
FIX = (
    "the builder copies the verdict, each of its reasons, the checks line and the line of each "
    "decision taken for the owner, word for word, from the file of the lines Lem gives (lem "
    "land explainer {0} writes it again) into the page, where a person sees it, and into its "
    "Markdown version; then this runs again"
)


# Each draft's path, with its text as the check reads it.
type Texts = tuple[tuple[str, str], ...]


def texts_of(drafts: Drafts) -> Texts:
    """Each draft by its path, with its text as the check reads it: the Markdown as it is, the
    page as a person sees it."""
    markdown = explainer_draft.text_of(drafts.markdown, "Markdown version")
    page = explainer_draft.text_of(drafts.page, "page")
    return (
        (str(drafts.page), page_seen.seen(page)),
        (str(drafts.markdown), page_seen.flat(markdown)),
    )


def held_lines(record: Record, reasons: tuple[str, ...]) -> tuple[str, ...]:
    """The lines of the verdict with `reasons` and the checks line of the task of `record`, as
    the file of the lines Lem gives the page holds them (`explainer_given`)."""
    return (*explainer_given.verdict_lines(reasons), explainer_given.checks_of(record))


def lacking(
    record: Record,
    one_lab: OneLab,
    drafts: Drafts | None,
    not_green: explainer_given.Open,
) -> Refusal | None:
    """Why the drafts `drafts` of the page of the task of `record` leave out a line of the
    verdict with the reasons `not_green` reads now, the checks line, or a decision taken for the
    owner, with `one_lab`; None when both hold each one, and for no drafts, which reads no
    reason."""
    if drafts is None:
        return None
    texts = texts_of(drafts)
    unheld = verdict_left(texts, held_lines(record, not_green()))
    decisions = pr_decisions.taken_for(record.task)
    left = left_out(texts, decisions, one_lab) if decisions else ""
    said = (
        *((VERDICT_LEFT.format(unheld),) if unheld else ()),
        *((DECISIONS_LEFT.format(left),) if left else ()),
    )
    if not said:
        return None
    return Refusal(
        VERDICT_CODE if unheld else CODE,
        "; and ".join(said),
        FIX.format(record.task.slug),
    )


def verdict_left(texts: Texts, lines: tuple[str, ...]) -> str:
    """Each line of `lines` that a draft of `texts` does not hold, with that draft, in their
    order; "" when each draft holds each one."""
    return "; ".join(
        UNHELD.format(line, path)
        for line in lines
        for path, text in texts
        if not page_seen.times(text, line)
    )


def left_out(texts: Texts, decisions: tuple[Taken, ...], one_lab: OneLab) -> str:
    """Each decision of `decisions` whose line, with `one_lab`, a draft of `texts` does not
    hold, with that draft, in the order of the record; "" when none. Each line is counted, as
    `merge_picks.missing` counts it in the pull request: when several decisions have one line
    (Yes, No, then Yes again for the same question), a draft holds it once for each, and the
    later ones beyond the times it holds it are left out."""
    lines = tuple(pr_decisions.line_of(found, one_lab) for found in decisions)
    return "; ".join(
        LACKS.format(found.id, found.what, path)
        for place, found in enumerate(decisions)
        for path, text in texts
        if beyond(text, lines, place)
    )


def beyond(text: str, lines: tuple[str, ...], place: int) -> bool:
    """Whether the line at `place` of `lines` comes more times up to that place than the flat
    text `text` holds it."""
    line = lines[place]
    wanted = lines[: place + 1].count(line)
    return wanted > page_seen.times(text, line)
