"""The wait of `lem seat prompt` at the reviewer's pane, read by its stable token, so that a swap
of the pair's panes moves nothing. It reads the pane's visible screen and the session tree, and
writes nothing into any pane.

A task that holds the prompt's hold on entry, which a command stopped after its put left, gives
it to the command, which takes the later looks at once. Else the first look, before any put,
reads only `gone` (no pane holds the token, or a shell holds it) and then `ready` (no prompt's
words on the screen), and ends on either with no hold. While the prompt shows, the task holds for
the owner's step (`prompt_hold`), and each later look ends in at most one way, in this order:
`cleared` (the hold is no longer the command's, which lifts nothing), `gone`, `ready`. A
terminal that does not answer is read again at the next look.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING, Literal

from lem.app.sessions import agents, prompt_hold
from lem.model.landing import waits_for
from lem.ports.terminal import Unreadable
from lem.records.base import Frozen
from lem.records.holds import Blocked
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.ports.terminal import Held, Terminal

type End = Literal["ready", "gone", "cleared"]
# What one look saw: an end, the prompt still on the screen, or None for a terminal that did
# not answer.
type Seen = Literal["ready", "gone", "asks"] | None
type Pause = Callable[[float], None]
type Clock = Callable[[], datetime]
READY = "ready"
GONE = "gone"
CLEARED = "cleared"
ASKS = "asks"
# The journal's line of each end that lifts the hold.
LINES = MappingProxyType(
    {
        READY: 'the reviewer\'s prompt "{words}" left its pane: the talk goes on',
        GONE: 'the reviewer\'s agent ended at its prompt "{words}", or its pane closed',
    }
)


class Asked(Frozen, frozen=True, kw_only=True):
    """The wait asked for: the task, the pair's session, the reviewer pane's stable token, the
    prompt's words, and the seconds between two looks."""

    slug: str
    session: str
    token: str
    words: str
    every: float


class Ended(Frozen, frozen=True, kw_only=True):
    """How the wait ended, the task's status then, and whether the task held for the prompt
    during it."""

    end: End
    task: str
    status: str
    held: bool


def waited(here: Here, asked: Asked, pause: Pause, clock: Clock) -> Ended:
    """Look until the wait ends: under a prompt hold the task holds on entry, or first with no
    hold and then under the hold it puts."""
    task = tasks.read(here.where.state, asked.slug).task
    prompt_hold.ended(task)
    mine = prompt_hold.adopted(task, asked.words)
    if mine is None:
        placed = first(here.ports.terminal, asked, pause, clock)
        if not isinstance(placed, Blocked):
            return ending(here, asked, placed, held=False)
        mine = prompt_hold.put(here.where.state, asked.slug, asked.words, placed)
        pause(asked.every)
    ended = later(here, asked, mine, clock)
    while ended is None:
        pause(asked.every)
        ended = later(here, asked, mine, clock)
    return ended


def first(
    terminal: Terminal, asked: Asked, pause: Pause, clock: Clock
) -> End | Blocked:
    """The first look, taken again while the terminal does not answer: `gone` or `ready`, or,
    while the prompt shows, its hold, which names the side that holds the token and the
    session's name, both from the same read of the terminal as the look."""
    placed = None
    while placed is None:
        listed = terminal.held()
        shown = seen_in(terminal, asked, listed)
        if shown is not None and shown != ASKS:
            return shown
        found = None if shown is None else session_of(listed, asked.session)
        placed = None if found is None else hold_of(found, asked, clock())
        if placed is None:
            pause(asked.every)
    return placed


def hold_of(found: Held, asked: Asked, now: datetime) -> Blocked | None:
    """The prompt's hold, which names the side the token is in, as the read `found` of the
    pair's session gives it, and the session's name, its id when the terminal gives none; never
    the token. None when no pane of the session holds the token."""
    side = found.sides.get(asked.token)
    if side is None:
        return None
    name = found.name or asked.session
    return waits_for.of_prompt(words=asked.words, side=side, session=name, now=now)


def later(
    here: Here, asked: Asked, mine: prompt_hold.Mine, clock: Clock
) -> Ended | None:
    """One look under the hold: `cleared`, `gone` or `ready`, or None while the prompt
    shows."""
    state = here.where.state
    if not mine.owns(tasks.read(state, asked.slug).task):
        return ending(here, asked, CLEARED, held=True)
    shown = seen(here.ports.terminal, asked)
    if shown is None or shown == ASKS:
        return None
    line = LINES[shown].format(words=asked.words)
    lifted = prompt_hold.lift(state, mine, line, clock())
    return ending(here, asked, shown if lifted else CLEARED, held=True)


def ending(here: Here, asked: Asked, end: End, *, held: bool) -> Ended:
    """The end, with the task's status as its record says now."""
    task = tasks.read(here.where.state, asked.slug).task
    return Ended(end=end, task=task.slug, status=task.status, held=held)


def seen(terminal: Terminal, asked: Asked) -> Seen:
    """One look at the pane of the token (`seen_in`), from a read of the terminal now."""
    return seen_in(terminal, asked, terminal.held())


def seen_in(
    terminal: Terminal, asked: Asked, listed: tuple[Held, ...] | Unreadable
) -> Seen:
    """One look at the pane of the token by the read `listed`: `gone` when no pane of the
    session holds it or a shell does, `ready` when the prompt's words are not on its visible
    screen, `asks` when they are; None when the terminal does not answer or has not drawn the
    pane."""
    if isinstance(listed, Unreadable):
        return None
    found = session_of(listed, asked.session)
    tokens = found.tokens if found else {}
    runs = agents.agent_runs(tokens.get(asked.token, ()))
    if not runs:
        return None if runs is None else GONE
    screen = terminal.text(asked.session, asked.token)
    if isinstance(screen, Unreadable):
        return None
    return ASKS if asked.words in screen else READY


def session_of(listed: tuple[Held, ...] | Unreadable, session: str) -> Held | None:
    """The session `session` of a read of the terminal, found in no regard to case; None when
    the read lists no such session or did not read."""
    if isinstance(listed, Unreadable):
        return None
    wanted = session.upper()
    return next((one for one in listed if one.id.upper() == wanted), None)
