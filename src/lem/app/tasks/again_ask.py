"""`lem task again SLUG --ask`: Lem puts the start again to the owner, with what it does to the
task, before his word can prove it.

The ask goes where the ruling "A question of a task has one place, and the moment decides it"
puts a task's question: a line in the task's session while the task is a talk he is in
(`model/asks/place.py`, `talk`), else a question with the one choice Start again in the task's
thread of his Inbox, where his words typed in the session answer too. It is never refused for a
task that runs without him or whose questions a move took to his Inbox, since it answers his
own word; so it does not go through `place.talk_asked`. The question goes as the task's own
session while an agent runs in its pane, else as nobody, never as the session that asks: the
Inbox brings his reply to that session, or the board server wakes the task's session for it. Its
receipt goes into `again.json` (`records/again.py`), never into the task's record: the moment,
the question his reply answers, and the session it went to. A task that ended is refused with
the line that names `/lem new`, and a start again under way asks nothing.
"""

import os
from typing import TYPE_CHECKING, Literal

from lem.adapters import plannotator_inbox
from lem.app.asks import inbox as inboxes
from lem.app.sessions import here, identity, listing
from lem.app.tasks import again_file, again_refusals, release
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import place
from lem.model.task import again_task
from lem.ports.plannotator_inbox import Message
from lem.records.again import Asked
from lem.records.base import Frozen
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.base import Moment
    from lem.records.record import Record


class Put(Frozen, frozen=True, kw_only=True):
    """What `--ask` says: the task, where the question waits, the thread's link, and the line
    the session says."""

    task: str
    place: Literal["session", "inbox"]
    thread: str | None = None
    say: str


def question_of(record: Record) -> str:
    """The question: start the task again, with what that does to it."""
    task = record.task
    landing = record.landing
    pull = None if landing is None else landing.pull
    closes = "" if pull is None else f", pull request {pull.number} closes"
    kept = (
        f"its branch {task.branch} stays under the tag {again_task.tag_of(task.slug)}, its "
        f"worktree and its branch go{closes}"
        if task.branch
        else f"it has no branch yet{closes}"
    )
    return (
        f"Start {task.slug} again? It ends, {kept}, and a new task opens from the base with "
        "its ask and what it learned."
    )


def under_way(slug: str) -> Refusal:
    """The refusal of an ask while a start again of the task is under way."""
    return Refusal(
        "again-under-way",
        f"a start again of {slug} is under way, with the owner's word in its again.json: "
        "nothing is put to him again",
        f"lem task again {slug} finishes it",
    )


def message_of(slug: str, question: str, now: Moment) -> Message:
    """The question in the task's thread, with the one choice Start again and its own key."""
    return Message(
        thread=slug,
        body=f":::question\n{question}\n\n- [ ] Start again\n:::\n",
        idempotency_key=f"lem-{slug}-again-{clock.compact(now)}",
    )


def recipient(folder: Path, slug: str, now: Moment) -> str | None:
    """The task's own session while an agent runs in its pane (`listing.task_session`, the
    line `reply_line.reached` gives), named as the Inbox names it; None with no such session,
    or when the terminal cannot say."""
    try:
        entry = listing.task_session(here.local(folder), slug, now)[0]
    except Refusal:
        return None
    if not (entry.live and entry.agent is True):
        return None
    if entry.harness is None or entry.agent_session is None:
        return None
    return identity.named(entry.harness, entry.agent_session)


def said(question: str, url: str, slug: str, to: str | None) -> str:
    """The line the asking session says: where he answers, and, when the question went to
    another session than this one, that the task's session takes his answer."""
    if to is not None and to == identity.current(os.environ):
        return f"{question} Answer Start again in the Inbox ({url}), or type it here."
    return (
        f"{question} Answer Start again in the Inbox ({url}). The session of {slug} takes "
        "his answer, and this session takes no step on it."
    )


def sent(folder: Path, record: Record, question: str, now: Moment) -> Put:
    """The question in the task's thread of the owner's Inbox, sent as the task's own session
    while one lives, else as nobody, never as the caller; its receipt and its recipient in
    `again.json`."""
    slug = record.task.slug
    to = recipient(folder, slug, now)
    inbox = inboxes.bound(folder, plannotator_inbox.calling_as(os.environ, to))
    inboxes.running(inbox)
    receipt = inbox.send(message_of(slug, question, now))
    asked = Asked(
        at=now,
        thread_id=receipt.thread_id,
        message_id=receipt.message_id,
        key=receipt.questions[0].key if receipt.questions else None,
        to=to,
    )
    again_file.asked(places.workspace(folder), slug, asked)
    return Put(
        task=slug,
        place="inbox",
        thread=receipt.url,
        say=said(question, receipt.url, slug, to),
    )


def asked(folder: Path, slug: str) -> Put:
    """Put the start again of the task `slug` to the owner in its one place."""
    where = places.workspace(folder)
    record = release.checked(where.state, slug)
    if again_file.pending(where, slug) is not None:
        raise under_way(slug)
    again_refusals.ended(record)
    question = question_of(record)
    now = clock.now()
    if not place.talk(record.task):
        return sent(folder, record, question, now)
    again_file.asked(where, slug, Asked(at=now))
    say = f'{question} Type "start it again", or "yes", to start it again.'
    return Put(task=slug, place="session", say=say)
