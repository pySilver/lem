"""The owner's words from his Inbox: a reply in a task's thread whose whole text is "go alone",
"go alone, plan only", "with me", "busy" or "back" (`docs/plans/2026-12-05-go-alone-and-the-count-
of-waits.md`, criteria 1, 5, 6, 7 and 8, task 3).

Each word runs the use case of its typed form, with the moment the Inbox took his reply, so a word
from his phone read late keeps its place before a later typed one: a word on the task through
`app/tasks/alone.py`, which wakes the task's live session when the word was said outside it;
"busy" and "back" through `busy_heard.py` for every repository of the machine's board, as `lem
owner busy` and `lem owner back` do. Lem's board server takes them at each look, in every
workspace of the machine at once (`addons/inbox/words_all.py`), and a session of the task at
`lem ask show` and `lem ask took --inbox`, before it reads his answers (`heard_inbox.py`).

Once a word ran, or was refused for good (the task ended, its merge went its way), its reply goes
on the task's record (`Task.heard`), and no take runs it again: the server's after a session's,
a session's after the server's, or either after a stop. A word refused for good first gets one
message in the thread of its reply, which says why it changed nothing (`heard_told.py`), before
the reply is kept: a send that fails leaves the reply to the next take, which sends it again
under the same key. A refusal that may pass (no Inbox, a write that came first) leaves the reply
to the next take, with its why, and sends nothing, as the next take tries the word again
(`docs/plans/2026-12-06-his-inbox-words-always-answered.md`, task 2 and decision 1). A take
that two runs make at once, or a stop before the reply is kept, runs the word again, which
changes nothing: a word not newer than the task's own, the mark only where none is, "busy" at
the file's own moment only sweeps again, and a message again is the first one.

The threads of a task that ended are read too, as his "busy" or "back" there is his word all the
same; a word on such a task is refused as `ended`. Of the "busy" and "back" that one look of the
server reads in every workspace of the machine, only the newest runs: each older one is kept on
its task's record and runs nothing (`heard_kept.py`), as the two set one state of the machine
and the newest is the state he left
(`docs/plans/2026-12-06-his-inbox-words-always-answered.md`, task 1).
"""

from typing import TYPE_CHECKING

from lem.app.asks import inbox_heard
from lem.app.owner import busy_heard, heard_kept, heard_told
from lem.app.tasks import alone
from lem.kernel.errors import Refusal
from lem.model.decisions import book
from lem.model.owner import words
from lem.model.task import alone_word
from lem.store import tasks

if TYPE_CHECKING:
    from lem.app.tasks.alone_reach import Reach

# The refusals of a word that no later take can change: the task ended, or its merge went its
# way (`model/task/alone_word.py`, `model/decisions/book.py`), each with its message.
FINAL = frozenset(heard_told.TOLD)
type Taken = tuple[inbox_heard.WordTaken, ...]


def on_task(reach: Reach, slug: str, heard: inbox_heard.Heard) -> str:
    """Run a word on the task said at the reply's moment: the line for the owner. A task that
    ended refuses it as `ended` first, before the release check of `alone.said`, which would
    refuse a landed task of an older release with a code no later take changes, and write a
    release hold on its ended record."""
    book.writable(tasks.read(reach.here.where.state, slug).task)
    word = alone_word.Word(
        said=alone_word.WITH_ME if heard.word == words.WITH_ME else alone_word.ALONE,
        at=heard.at,
        plan_only=heard.word == words.PLAN_ONLY,
    )
    return alone.line(slug, alone.said(reach, slug, word))


def waits(heard: inbox_heard.Heard, why: str) -> inbox_heard.WordTaken:
    """The word of `heard` left to the next take, with why it waits."""
    return inbox_heard.WordTaken(
        reply=heard.reply, word=heard.word, said=why, took=False
    )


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
    """Run one word, and keep its reply on the task's record once it ran, or once it was
    refused for good and the message that says why went to the reply's thread."""
    try:
        said = ran(reach, machine, slug, heard)
    except Refusal as refusal:
        if refusal.code not in FINAL:
            return waits(heard, refusal.why)
        untold = heard_told.told(reach.inbox, slug, heard, refusal.code)
        if untold is not None:
            return waits(heard, f"{refusal.why}; {heard_told.UNTOLD}: {untold}")
        said = refusal.why
    heard_kept.keep(reach.here.where.state, slug, heard.reply)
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
