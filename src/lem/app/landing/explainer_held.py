"""The check of `lem land explainer --made` that the owner's merge page holds every decision taken
for him (`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`, criterion 2): each
decision of the record now that he did not take, by its line in the pull request
(`pr_decisions.taken_lines`), must be in both drafts, the Markdown version and the page as a
person sees it (`model/landing/page_seen.py`). Drafts that leave one out are refused before any
write, with each decision and the draft that lacks it. A task with no decision taken for him
passes at once, and reads no draft here.
"""

from typing import TYPE_CHECKING

from lem.app.landing import pr_decisions
from lem.app.tasks import explainer_draft
from lem.kernel.errors import Refusal
from lem.model.landing import page_seen

if TYPE_CHECKING:
    from lem.app.landing.explainer_made import Drafts
    from lem.model.decisions.experts import OneLab
    from lem.records.decisions import Taken
    from lem.records.record import Record

CODE = "explainer-decisions"
LACKS = "decision {0} ({1}) is not in {2}"
FIX = (
    "the builder copies the line of each decision taken for the owner, word for word, from "
    "the file of the lines Lem gives (lem land explainer {0} names it) into the page, where a "
    "person sees it, and into its Markdown version; then this runs again"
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


def lacking(record: Record, one_lab: OneLab, drafts: Drafts | None) -> Refusal | None:
    """Why the drafts `drafts` of the page of the task of `record` leave out a decision taken
    for the owner, with `one_lab`; None when both hold each one, and for no drafts."""
    decisions = pr_decisions.taken_for(record.task)
    if drafts is None or not decisions:
        return None
    left = left_out(texts_of(drafts), decisions, one_lab)
    if not left:
        return None
    return Refusal(
        CODE,
        f"the drafts leave out decisions taken for the owner: {left}",
        FIX.format(record.task.slug),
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
