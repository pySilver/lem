"""The draft of the criteria's ask from the task's `criteria.md`
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The criteria answer"): its Markdown with the
criteria's grilling, the copy of the criteria it attaches, its kind from their `Size:` line, and the
mark of the bytes it shows; refused when the Inbox would read a fence of the criteria as open."""

from typing import TYPE_CHECKING

from lem.app.criteria import texts
from lem.app.criteria.grilled_words import grilled_of
from lem.model.asks import criteria_text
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


def drafted(here: Here, record: Record, raw: bytes) -> Drafted:
    """The draft of the ask of the criteria `raw`, the bytes of the task's `criteria.md`."""
    text = texts.text_of(raw, here.sheet)
    inbox_fences.checked(text, str(here.sheet))
    grilled = grilled_of(here.folder, record.task)
    return Drafted(
        markdown=criteria_text.text_of(here.slug, text, grilled),
        copy=criteria_text.copy_of(text),
        kind=criteria_text.kind_of(sheet_of(text, COPY).size),
        shown=digest.shown(raw),
    )
