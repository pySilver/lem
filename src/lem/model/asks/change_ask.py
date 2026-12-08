"""The owner's one Yes or No on a criterion that his help on a breaker changed (criterion 9 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`; its decision 25, and the third
chart of its "How it works").

Lem writes the ask from the change, as it writes the criteria's ask, and in the same write as the
change, so no session can stop between the two: a heading, then one `:::question` whose first
line holds the whole question, `Before: WAS. After: NOW. Yes or No?`, which a line says in the
terminal as it is (`blocks.read_block` keeps the first line), and a bare Yes and No. It carries
no `Recommended:` line: the change is his own, and Lem takes no pick for him, so "go alone" and
"busy" leave it open (`alone_picks.taken`). The ask keeps the change's number in its key
`change`. His Yes keeps the change; the write of his No records it back (`change_back.py`).

A criterion whose text holds a picture, a table or a chart makes the ask a page (`kind.py`), which
carries the explainer the session made for it, as every page that reaches the owner does
(`explaining.py`), and is refused without one before anything of it is written.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import kept, kind, made, reading
from lem.model.decisions import criterion
from lem.records.decisions import Taken

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.asks import Ask
    from lem.records.record import Record
    from lem.records.task import Task

# The two options of the ask, bare, so that the ask is a line.
CONFIRMED = "Yes"
REFUSED = "No"


def helped(task: Task, decision: int | None) -> bool:
    """Whether `decision` is the owner's help on a breaker, which makes a change his."""
    return any(
        isinstance(one, Taken)
        and one.id == decision
        and one.by == "owner"
        and one.breaker is not None
        for one in task.decisions
    )


def flat(text: str | None) -> str:
    """A criterion's text in one line, without its last full stop: its sentence and the
    steps of its case, its spaces made one."""
    return " ".join((text or "").split()).rstrip(".")


def prompt_of(asked: criterion.Asked) -> str:
    """The whole question in one line: the criterion before and after, and Yes or No; a
    criterion that is not there on one side is named by its number."""
    gone = f"no criterion {asked.number}"
    was = gone if asked.how == "added" else flat(asked.was)
    now = gone if asked.how == "removed" else flat(asked.now)
    return f"Before: {was}. After: {now}. Yes or No?"


def text_of(slug: str, asked: criterion.Asked) -> str:
    """The ask's Markdown: its heading, and one question with a bare Yes and No."""
    lines = (
        f"# The change of criterion {asked.number} of {slug}",
        "",
        ":::question",
        prompt_of(asked),
        "",
        f"- [ ] {CONFIRMED}",
        f"- [ ] {REFUSED}",
        ":::",
        "",
    )
    return "\n".join(lines)


def drafted(record: Record, asked: criterion.Asked, now: datetime) -> tuple[Ask, str]:
    """The task's next ask, of the change `asked`, written `now`, and its Markdown; its
    digest and its place are set once its file is stored."""
    slug = record.task.slug
    text = text_of(slug, asked)
    parsed = reading.read(text, "the ask of a criterion's change")
    number = len(record.task.asks) + 1
    return made.made(slug, number, parsed, kind.kind_of(parsed), now), text


def checked(record: Record, asked: criterion.Asked, now: datetime) -> None:
    """Refuse the change `asked` when the criteria as they stand refuse it, before anything of
    its ask is written."""
    criterion.recorded(record, asked=asked, now=now)


def made_with(
    record: Record, *, asked: criterion.Asked, ask: Ask, now: datetime
) -> Record:
    """The record with the change `asked` and its ask `ask`, already in its place
    (`explaining.placed_in`), the ask keeping the change's number, in one write."""
    after = criterion.recorded(record, asked=asked, now=now)
    change = after.task.decisions[-1]
    return kept.kept(after, replace(ask, change=change.id))
