"""`lem ask put SLUG --file FILE`: an ask checked, written once into the task's folder and its
record, and put in its one place (`docs/plans/2026-12-05-one-question-one-place.md`, "How it
works"; `model/asks/place.py`).

The file's Markdown is checked first (`checked.py`), and its kind told from its parts. In a talk
the ask waits in the task's session alone: it is recorded with its place, nothing sends it, and
no Inbox need run; the session says a line's question in the terminal, or opens its page with
`lem ask page`. Every other ask goes to the task's thread in the owner's Inbox only, sent as the
session that runs it: the Inbox must run, the ask, its stored file and its idempotency key go on
record before the send, and the receipt after it, so an ask whose send did not happen is sent by
the next `lem ask show`; the session says one line with the questions, the thread's link and that
the owner may type his answer there. The sender is the session that runs the command, with its
Claude Code id (`CLAUDE_CODE_SESSION_ID` of its shell), which the server compares with the live
session's.

The place is read again in the write that records the ask (`recorded.py`). In a task that goes
alone now, by the owner's word on it or his "busy", the checked ask is not sent and not recorded:
each question takes its recommended option as a decision of Lem's (`put_alone.py`), and the Inbox
need not run; when the task went alone after that first check, the write records the ask already
taken.
"""

from typing import TYPE_CHECKING

from lem.app.asks import checked, put_alone, put_taken, recorded, send
from lem.app.asks import inbox as inboxes
from lem.app.tasks import alone_read, release
from lem.kernel import clock
from lem.model.asks import made, place
from lem.records.asks import Kind
from lem.records.base import Frozen
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Inbox
    from lem.records.asks import Ask


# What the session says of an ask of a talk that opens a page over it.
PAGE = "A page over the session: lem ask page {0} {1}"


class Put(Frozen, frozen=True, kw_only=True):
    """What the command says: the ask's id and kind, the thread's link, the stored file, the
    line the session says in the terminal, and each effect an older ask owes that did not run
    and stays due."""

    ask: str
    kind: Kind
    thread: str
    path: str
    say: str
    due: tuple[str, ...] = ()


def questions_of(ask: Ask) -> str:
    """The ask's questions as one line says them: its one prompt, or each prompt by its
    number, never its title alone."""
    if len(ask.questions) == 1:
        return ask.questions[0].prompt
    numbered = (f"Q{one.number}. {one.prompt}" for one in ask.questions)
    return " ".join(numbered)


def said(slug: str, ask: Ask) -> str:
    """The line the session says in the terminal: in a talk, a line's question, or where its
    page opens; in the Inbox, the questions, the thread's link, and that the owner may type his
    answer here."""
    if ask.place == place.IN_SESSION:
        if ask.kind == "line":
            return ask.questions[0].prompt
        return PAGE.format(slug, ask.id)
    link = ask.receipt.url if ask.receipt else ""
    asked = questions_of(ask)
    return f"{asked} Answer in the Inbox ({link}), or type your answer here."


def put(
    folder: Path, slug: str, asked: recorded.Asked, inbox: Inbox
) -> Put | put_alone.Took:
    """Check the ask, write it in its place, and send it as the session when its place is the
    Inbox, which must run then, before anything is written. In a task that goes alone, take its
    questions for the owner instead."""
    workspace = places.workspace(folder)
    text = checked.text_of(asked.path)
    record = release.checked(workspace.state, slug)
    parsed = checked.checked(record, asked.path, text, asked.replaces)
    busy = alone_read.word()
    if alone_read.takes_options(record.task, busy):
        return put_alone.took(workspace, slug, parsed, busy)
    if place.placed(record.task, busy) == "inbox":
        inboxes.running(inbox)
    return put_in_place(workspace, slug, asked, text, inbox)


def put_in_place(
    workspace: places.Workspace,
    slug: str,
    asked: recorded.Asked,
    text: str,
    inbox: Inbox,
) -> Put | put_alone.Took:
    """Write the checked ask `text` in its place, which its write reads, and send it to the
    Inbox `inbox` as the session when that is its place; what the command says of it."""
    where = (workspace.state, slug)
    done = recorded.written(*where, asked, text)
    if done.taken:
        return put_taken.took(workspace, slug, done)
    if done.ask.place == place.IN_SESSION:
        return put_of(where, done.ask)
    sender = made.sender_of(asked.claude)
    ask = send.sent(inbox, where, done.ask, sender, clock.now())
    return put_of(where, ask)


def put_of(where: tuple[Path, str], ask: Ask) -> Put:
    """What the command says of the ask on record in the task `where` names (its state folder
    and its slug)."""
    state, slug = where
    folder = places.task_folder(state, slug)
    return Put(
        ask=ask.id,
        kind=ask.kind,
        thread=ask.receipt.url if ask.receipt else "",
        path=str(folder / ask.path),
        say=said(slug, ask),
    )
