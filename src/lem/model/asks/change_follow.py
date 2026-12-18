"""Lem's question after the owner's No on a criterion that his help on a breaker changed: what the
criterion should say instead, in his words.

The write of his No records the change back and this question in one write
(`change_back.answered`), so no session can stop between the two, and the question has the place
of the change's ask: the task's session when he typed his help there, else the task's thread in
his Inbox. One `:::question-text` keeps the number in `change` and gives Lem no option to take
for him. An ask of the Inbox goes out with the next `lem ask show`, or with the look of Lem's
board server while the task has no live session (`kept.unsent`).

A criterion with a picture, a table or a chart makes the question a page. It is a question page,
which needs no explainer, so it carries none, no explainer's line and no attachment, also when
the change's ask came with one; an ask of this kind that a release before put on record keeps
what it carries.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import kind, made, reading
from lem.model.asks.change_ask import flat

if TYPE_CHECKING:
    from datetime import datetime

    from lem.model.asks.change_back import Backed
    from lem.records.asks import Ask
    from lem.records.decisions import CriterionChanged
    from lem.records.record import Record

ADDED = "added"
# A question as Lem drafts it: the ask, and its Markdown.
type Drafted = tuple[Ask, str]


def prompt_of(change: CriterionChanged, number: int) -> str:
    """The question in one line: the criterion at `number` as his No left it, and what it should
    say instead."""
    if change.how == ADDED:
        return f"Criterion {number} is not added. What should it say instead?"
    return f"Criterion {number} says again: {flat(change.was)}. What should it say instead?"


def text_of(slug: str, change: CriterionChanged, number: int) -> str:
    """The ask's Markdown: its heading, and one question in words."""
    lines = (
        f"# What criterion {number} of {slug} should say",
        "",
        ":::question-text",
        prompt_of(change, number),
        ":::",
        "",
    )
    return "\n".join(lines)


def drafted(record: Record, backed: Backed, now: datetime) -> Drafted:
    """The task's next ask, of the criterion that the owner's No of `backed` set back (the
    change, and the criterion's number as the criteria stand), written `now`, and its Markdown;
    its digest and its place are set once its file is stored."""
    task = record.task
    text = text_of(task.slug, backed[0], backed[1])
    parsed = reading.read(text, "the question after the owner's No on a change")
    number = len(task.asks) + 1
    ask = made.made(task.slug, number, parsed, kind.kind_of(parsed), now)
    return replace(ask, change=backed[0].id), text
