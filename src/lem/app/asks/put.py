"""`lem ask put SLUG --file FILE`: an ask checked, written once into the task's folder and its
record, and sent to the task's Inbox thread as the session that runs it
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One question, one record" and "Who
sends").

The file's Markdown is checked first (`checked.py`), and its kind told from its parts; then the
Inbox must run. The ask, its stored file and its idempotency key go on record before the send,
and the receipt after it, so an ask whose send did not happen is sent by the next `lem ask
show`. The sender is the session that runs the command, with its Claude Code id
(`CLAUDE_CODE_SESSION_ID` of its shell), which the server compares with the live session's.
"""

from typing import TYPE_CHECKING

from lem.app.asks import checked, recorded, send
from lem.app.asks import inbox as inboxes
from lem.app.tasks import release
from lem.kernel import clock
from lem.model.asks import made
from lem.records.asks import Kind
from lem.records.base import Frozen
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Inbox
    from lem.records.asks import Ask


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


def said(slug: str, ask: Ask) -> str:
    """The line the session says in the terminal: a line's question with the thread's link,
    or where the page opens."""
    link = ask.receipt.url if ask.receipt else ""
    if ask.kind == "line":
        prompt = ask.questions[0].prompt
        return f"{prompt} Answer here, or in the Inbox: {link}"
    return f"A page at the Mac: lem ask page {slug} {ask.id}. In the Inbox: {link}"


def put(folder: Path, slug: str, asked: recorded.Asked, inbox: Inbox) -> Put:
    """Check the ask, write it, and send it as the session; refused when the Inbox does not
    run, before anything is written."""
    state = places.workspace(folder).state
    text = checked.text_of(asked.path)
    checked.checked(release.checked(state, slug), asked.path, text, asked.replaces)
    inboxes.running(inbox)
    ask = recorded.written(state, slug, asked, text)
    sender = made.sender_of(asked.claude)
    done = send.sent(inbox, (state, slug), ask, sender, clock.now())
    return Put(
        ask=done.id,
        kind=done.kind,
        thread=done.receipt.url if done.receipt else "",
        path=str(places.task_folder(state, slug) / done.path),
        say=said(slug, done),
    )
