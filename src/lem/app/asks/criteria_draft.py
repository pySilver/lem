"""The draft of the criteria's ask from the task's `criteria.md`
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The criteria answer"): its Markdown with the
parts above the criteria (`criteria_parts.py`) and the criteria's grilling, the copy of the
criteria it attaches, its kind from their `Size:` line, and the mark of the bytes it shows;
refused when the Inbox would read a fence of the criteria as open, or a question block of the
whole Markdown on other lines than Lem (`model/asks/inbox_blocks.py`): a line of the grilling or
of a part above the criteria can still open a block of the Inbox after display math
(`$$x$$ :::note`), which would run over Lem's question. The refusal comes before the ask is
stored or recorded, so a second put after the fix meets no ask of the same criteria that
waits."""

from typing import TYPE_CHECKING

from lem.app.asks import criteria_parts
from lem.app.criteria import texts
from lem.app.criteria.grilled_words import grilled_of
from lem.kernel.errors import Refusal
from lem.model.asks import criteria_text, inbox_blocks, reading
from lem.model.criteria import digest, inbox_fences
from lem.model.criteria.read import sheet_of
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
    here: Here, record: Record, raw: bytes, session: str | None = None
) -> Drafted:
    """The draft of the ask of the criteria `raw`, the bytes of the task's `criteria.md`, with
    the session's part `session` above them."""
    text = texts.text_of(raw, here.sheet)
    inbox_fences.checked(text, str(here.sheet))
    grilled = grilled_of(here.folder, record.task)
    above = criteria_parts.above_of(here, record.task, text, session)
    markdown = criteria_text.text_of(here.slug, text, grilled, above)
    checked(here, markdown)
    return Drafted(
        markdown=markdown,
        copy=criteria_text.copy_of(text),
        kind=criteria_text.kind_of(sheet_of(text, COPY).size),
        shown=digest.shown(raw),
    )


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
        "its heading, the parts above the criteria, the criteria, their grilling and the "
        "question; nothing of it is on record",
        "change the line the refusal names in the part that holds it (the criteria in "
        "criteria.md, their grilling, or the session's part of --above) so that it opens no "
        "block of the Inbox, then put the criteria's ask again",
    )
