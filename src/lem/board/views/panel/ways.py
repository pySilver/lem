"""The ways from a thing that waits for the owner to where he answers it (`board_task.
session_action` and `inbox_action` on `main`): the task's session while it lives, that none
does, and the task's thread in the Inbox or why the phone cannot open it. A question has one
place, and the moment decides it: the session for a talk's wait, and for every other the Inbox,
where his words typed in the session are the one exception, but for a version of the mockup,
which he answers only on its card (`place_kept.on_card`). The board reads that place as the
write of the wait's ask or hold kept it (`model/asks/place_kept.py`). The click that goes to the
session is the header's and the row's (`go.py`): a way names the session in words, so that the
panel shows the click once.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.inputs.parts import Link
from lem.board.inputs.ways import Way
from lem.board.views import sessions
from lem.board.views.panel import go, inbox, opening
from lem.model.asks import place_kept

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World
    from lem.model.owner.looks import Rows

INBOX = "inbox"
THREAD = "Open the task’s thread in the Inbox"
# A version of the mockup in the Inbox, which he answers only on its card.
ON_CARD = "Answer on the version’s card in the Inbox."
# Where he answers another question in the Inbox, by whether its session is known and not gone,
# the one that takes his words typed in it.
ANSWER = MappingProxyType(
    {
        True: "Answer in the Inbox, or type your answer in the task’s session on the Mac.",
        False: "Answer in the Inbox.",
    }
)
# The first words of a note no session takes a reply to, with or without the way to the
# header's click.
GONE = MappingProxyType(
    {
        True: "{first}: open{again} one with “{label}” at the top of the panel.",
        False: "{first}.",
    }
)


def session_way(world: World, seen: Seen) -> Way | None:
    """The task's live session, or that none runs while the board opens one, or None."""
    session = seen.session
    if session and session.live:
        opened = sessions.acted(seen.acts)
        name = opened.name if opened else seen.record.task.slug
        said = f"The task’s session, “{name}”, is in agterm on the Mac."
        return Way(said=said)
    if not opening.opens(world, seen):
        return None
    return Way(said="No session of the task runs now.")


def inbox_link(world: World, slug: str, rows: Rows) -> Link | None:
    """The thread of the things `rows` of task `slug` in the owner's Inbox, once a message of
    them went there."""
    said = inbox.inbox_of(world, slug, rows)
    if said is None or said.thread is None:
        return None
    return Link(href=said.thread, label="Inbox", title=THREAD, out=True)


def inbox_ways(world: World, seen: Seen, rows: Rows) -> tuple[Way, ...]:
    """Where the owner answers when the task's thing went to his Inbox; none while it changes
    nothing of the session's line."""
    said = inbox.inbox_of(world, seen.record.task.slug, rows)
    if said is None:
        return ()
    if said.thread is None:
        why = Way(said=said.why or "", kind=INBOX)
        return (*session_ways(world, seen), why)
    link = Link(
        href=said.thread,
        label="Inbox",
        title=THREAD,
        out=True,
    )
    if said.asks:
        return (asked_way(link, seen),)
    if said.gone:
        return (gone_way(world, seen, link),)
    note = Way(
        said="The Inbox has a note of it, not a question.", link=link, kind=INBOX
    )
    return (*session_ways(world, seen), note)


def asked_way(link: Link, seen: Seen) -> Way:
    """A question of the task of `seen` in the Inbox: when the question of his wait stands in
    the task's session, that is its one place (a question that an older release sent there too);
    for a version of the mockup, its card in the Inbox alone; else the Inbox, or his words typed
    in the session while Lem knows it is not gone."""
    task = seen.record.task
    if place_kept.in_session(task):
        return Way(said="Answer in the task’s session on the Mac.")
    if place_kept.on_card(task):
        return Way(said=ON_CARD, link=link, kind=INBOX)
    session = seen.session
    typed = session is not None and session.gone is False
    return Way(said=ANSWER[typed], link=link, kind=INBOX)


def session_ways(world: World, seen: Seen) -> tuple[Way, ...]:
    """The session's way, as one or none."""
    session = session_way(world, seen)
    return (session,) if session else ()


def gone_way(world: World, seen: Seen, link: Link) -> Way:
    """A note of a task no session can take a reply to: why, and, where a click opens one,
    that the header does."""
    click = go.go_of(world, seen)
    opens = click is not None and opening.opens(world, seen)
    label = click.label if click is not None and opens else None
    said = f"{gone_first(seen, label=label)} The Inbox has a note, not a question."
    return Way(said=said, link=link, kind=INBOX)


def gone_first(seen: Seen, *, label: str | None) -> str:
    """Why no session takes a reply: it stopped, it does not answer, or none runs; with
    the header's click that opens one, by its words `label`, when the page offers it."""
    session = seen.session
    opens = label is not None
    if seen.stop is not None:
        first = "The task’s session stopped"
        return GONE[opens].format(first=first, again=" a fresh", label=label)
    if session is not None and session.live:
        return "The task’s session does not answer."
    first = "No session of the task runs now"
    return GONE[opens].format(first=first, again="", label=label)
