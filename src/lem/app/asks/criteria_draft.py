"""The draft of the criteria's ask from the task's `criteria.md`
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The criteria answer";
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, criterion 1): its Markdown, the
decision first, with the parts beside the criteria (`criteria_parts.py`, `criteria_folds.py`)
and each change of his marked in place (`model/asks/criteria_pairs.py`), the copy of the
criteria it attaches, its kind from their `Size:` line, and the mark of the bytes it shows. A
line, the fast track's one criterion, takes no card and no fold: inside its question it holds
only the line that says why the request is not his own sentence, when it is not. It is refused
when the Inbox would read a fence of the criteria as open, or the question block of the whole
Markdown on other lines than Lem (`model/asks/inbox_blocks.py`), such as a `:::` line inside the
question, where the Inbox ends it. The refusal comes before the ask is stored or recorded, so a
second put after the fix meets no ask of the same criteria that waits."""

from typing import TYPE_CHECKING

from lem.app.asks import criteria_folds
from lem.app.criteria import mode, texts
from lem.kernel.errors import Refusal
from lem.model.asks import (
    criteria_above,
    criteria_cards,
    criteria_marks,
    criteria_page,
    criteria_pairs,
    criteria_text,
    inbox_blocks,
    reading,
)
from lem.model.criteria import digest, inbox_fences
from lem.model.criteria.read import Sheet, sheet_of
from lem.model.criteria.unblocked import unblocked
from lem.records.asks import Kind
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.app.criteria.where import Here
    from lem.records.record import Record

COPY = "criteria.md"


class Drafted(Frozen, frozen=True, kw_only=True):
    """The criteria's ask before it is stored: its Markdown, the copy of the criteria, its kind,
    and the mark of the bytes it shows."""

    markdown: str
    copy: str
    kind: Kind
    shown: str


def drafted(
    here: Here, record: Record, raw: bytes, cards: criteria_cards.Cards | None = None
) -> Drafted:
    """The draft of the ask of the criteria `raw`, the bytes of the task's `criteria.md`, with
    the session's cards `cards` after them."""
    text = texts.text_of(raw, here.sheet)
    inbox_fences.checked(text, str(here.sheet))
    sheet = sheet_of(text, COPY)
    kind = criteria_text.kind_of(sheet.size)
    shown = criteria_marks.marked(text, criteria_pairs.marks_of(record.task, text))
    markdown = criteria_page.text_of(
        here.slug, shown, page_of(here, record, kind, (cards, sheet))
    )
    checked(here, markdown)
    return Drafted(
        markdown=markdown,
        copy=criteria_text.copy_of(text),
        kind=kind,
        shown=digest.shown(raw),
    )


def page_of(
    here: Here,
    record: Record,
    kind: Kind,
    given: tuple[criteria_cards.Cards | None, Sheet],
) -> criteria_page.Page | None:
    """The parts beside the criteria of a page, from the session's cards and the sheet of the
    criteria `given`; for a line, which takes no card and no fold (criterion 11 of the plan),
    only the line of `criteria_above.why_of` inside its question, or None for a request of his
    own: refused when the session gave cards for one."""
    cards, sheet = given
    if kind == "page":
        not_his = mode.not_his(record)
        return criteria_folds.page_of(here, record.task, cards, not_his, sheet.criteria)
    if cards is not None:
        raise Refusal(
            criteria_cards.CODE,
            f"the criteria of {here.slug} are the fast track's one criterion, a line, which "
            "takes no card",
            f"run lem ask put {here.slug} --criteria with no --cards",
        )
    why = criteria_above.why_of(record.task, mode.not_his(record))
    return criteria_page.Page(inside=unblocked(why)) if why else None


def checked(here: Here, markdown: str) -> None:
    """Refuse the criteria's ask `markdown` of the task `here` names when the Inbox would read a
    question block of it on other lines than Lem."""
    parsed = reading.read(markdown, str(here.sheet))
    fault = inbox_blocks.fault(parsed.inbox, parsed.blocks)
    if fault is None:
        return
    raise Refusal(
        "ask-blocks",
        f"the criteria's ask of {here.slug} lacks {fault}. Its lines are those of the message: "
        "its heading, the question, the read's line, the criteria, the cards and the folds; "
        "nothing of it is on record",
        "change the line the refusal names in the part that holds it (the criteria in "
        "criteria.md, the cards of --cards, directions.md, criteria-read.md, or the grilling) "
        "so that it opens no block of the Inbox, then put the criteria's ask again",
    )
