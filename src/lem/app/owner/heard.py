"""The owner's words from his Inbox: a reply in a task's thread whose whole text is "go alone",
"go alone, plan only", "with me", "busy" or "back" (`docs/plans/2026-12-05-go-alone-and-the-count-
of-waits.md`, criteria 1, 5, 6, 7 and 8, task 3).

Each word runs the use case of its typed form, with the moment the Inbox took his reply, so a word
from his phone read late keeps its place before a later typed one: a word on the task through
`app/tasks/alone.py`, which wakes the task's live session when the word was said outside it;
"busy" and "back" through `busy_heard.py` for every repository of the machine's board, as `lem
owner busy` and `lem owner back` do. Lem's board server takes them at each look (`addons/inbox/
words_taken.py`), and a session of the task at `lem ask show` and `lem ask took --inbox`, before
it reads his answers (`heard_inbox.py`).

Once a word ran, or was refused for good (the task ended, its merge went its way), its reply goes
on the task's record (`Task.heard`), and no take runs it again: the server's after a session's,
a session's after the server's, or either after a stop. A refusal that may pass (no Inbox, a
write that came first) leaves the reply to the next take, with its why. A take that two runs
make at once, or a stop before the reply is kept, runs the word again, which changes nothing:
a word not newer than the task's own, the mark only where none is, "busy" at the file's own
moment only sweeps again.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import inbox_heard
from lem.app.decisions.writing import updated
from lem.app.owner import busy_heard
from lem.app.tasks import alone
from lem.kernel.errors import Refusal
from lem.model.owner import words
from lem.model.task import alone_word

if TYPE_CHECKING:
    from lem.app.tasks.alone_reach import Reach
    from lem.records.record import Record

# The refusals of a word that no later take can change: the task ended, or its merge went its
# way (`model/task/alone_word.py`, `model/decisions/book.py`).
FINAL = frozenset(("ended", "merged", "merge-on-its-way"))
type Taken = tuple[inbox_heard.WordTaken, ...]


def kept(record: Record, *, reply: str) -> Record:
    """The record with the reply `reply` taken as the owner's word."""
    heard = tuple(dict.fromkeys((*record.task.heard, reply)))
    return replace(record, task=replace(record.task, heard=heard))


def on_task(reach: Reach, slug: str, heard: inbox_heard.Heard) -> str:
    """Run a word on the task said at the reply's moment: the line for the owner."""
    word = alone_word.Word(
        said=alone_word.WITH_ME if heard.word == words.WITH_ME else alone_word.ALONE,
        at=heard.at,
        plan_only=heard.word == words.PLAN_ONLY,
    )
    return alone.line(slug, alone.said(reach, slug, word))


def ran(
    reach: Reach, machine: busy_heard.Machine, slug: str, heard: inbox_heard.Heard
) -> str:
    """Run one word: the line for the owner."""
    if heard.word in words.MACHINE:
        return busy_heard.on_machine(machine, heard)
    return on_task(reach, slug, heard)


def one(
    reach: Reach, machine: busy_heard.Machine, slug: str, heard: inbox_heard.Heard
) -> inbox_heard.WordTaken:
    """Run one word, and keep its reply on the task's record once it ran or was refused for
    good."""
    try:
        said = ran(reach, machine, slug, heard)
    except Refusal as refusal:
        if refusal.code not in FINAL:
            return inbox_heard.WordTaken(
                reply=heard.reply, word=heard.word, said=refusal.why, took=False
            )
        said = refusal.why
    updated(reach.here.where.state, slug, partial(kept, reply=heard.reply))
    return inbox_heard.WordTaken(
        reply=heard.reply, word=heard.word, said=said, took=True
    )


def taken(
    reach: Reach,
    machine: busy_heard.Machine,
    slug: str,
    heard: tuple[inbox_heard.Heard, ...],
) -> Taken:
    """Run each word of the task `slug` in the order he said them."""
    return tuple(one(reach, machine, slug, word) for word in heard)
