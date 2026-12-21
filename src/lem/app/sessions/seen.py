"""What the terminal shows of the sessions now, read once for a command from every open window of
this Mac's own sessions: each session by its id in capitals, the ids of its panes, the programs
in its main and its right pane, and whether a session still carries its task. Every reader of
the pane of a task's agent takes it from this one read, never from a second read of the
terminal.

The pane of an open is the one that holds the open's stable token now (`Seen.side`): agterm
moves a terminal from the right to the left when the left one's shell exits, and both ways at a
swap; an open with no token names the main pane. Three states come of it (`Seen.carries`): live
(an agent runs in that pane, the terminal does not know yet, or it opened under a minute ago:
`agents.live`), gone (the read lists no such session, or no agent runs in that pane), and
`Unplaced`, never gone: a listed session none of whose panes holds the open's token, or an open of
the right pane that names no token, since the read cannot place the agent. Nothing is woken,
opened or taken for it. A session Lem closed is gone in every window (`Seen.carried`). A read
that fails is a refusal (`Unlisted`)."""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.app.sessions import agents, log
from lem.kernel.errors import Refusal
from lem.ports.terminal import LEFT, Pane, Unreadable

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.acts import Act, Open
    from lem.app.sessions.here import Here
    from lem.ports.terminal import Foreground, Side, Terminal


@dataclass(frozen=True, slots=True)
class Unplaced:
    """A listed session whose pane of its task's agent the read cannot place: the session as
    the read listed it. Neither live nor gone."""

    pane: Pane

    def refused(self, slug: str) -> Refusal:
        """The refusal of an act that would wake, open or take for the task `slug`."""
        session = self.pane.id
        return Refusal(
            "unplaced",
            f"agterm lists the session {session} of {slug}, but Lem cannot tell which of "
            "its panes holds the task's agent, so nothing reaches it and no second session opens",
            "the owner looks at the session; the board reads it again at its next look",
        )


# What a read says of the session of an open: its pane while it carries its task, its pane the
# read cannot place, or None when it is gone.
type Carried = Pane | Unplaced | None


@dataclass(frozen=True, kw_only=True, slots=True)
class Seen:
    """The terminal's sessions, by id in capitals, and the programs of their main panes
    (`grounds`) and of their right ones (`splits`)."""

    panes: dict[str, Pane]
    grounds: dict[str, Foreground]
    splits: dict[str, Foreground] = field(default_factory=dict)

    def pane(self, session: str) -> Pane | None:
        """The session `session`, when the terminal lists it."""
        return self.panes.get(session.upper())

    def ground(self, session: str, side: Side | None = LEFT) -> Foreground:
        """The program in the session's pane `side`, None when it is not known."""
        shown = self.grounds if side == LEFT else self.splits
        return None if side is None else shown.get(session.upper())

    def side(self, opened: Open | None) -> Side | None:
        """The pane of the session `opened` its task's agent runs in now (`side_in`)."""
        if opened is None:
            return LEFT
        return side_in(self.pane(opened.session), opened)

    def carries(self, opened: Open | None, now: datetime) -> Carried:
        """The pane of the session `opened` while it still carries its task, `Unplaced` while
        the read cannot place its agent, else None."""
        pane = self.pane(opened.session) if opened else None
        if opened is None or pane is None:
            return None
        side = self.side(opened)
        if side is None:
            return Unplaced(pane=pane)
        ground = self.ground(opened.session, side)
        alive = agents.live(ground, listed=True, opened=opened.at, now=now)
        return pane if alive else None

    def carried(
        self, opened: Open | None, acts: tuple[Act, ...], now: datetime
    ) -> Carried:
        """`carries`, but None for a session that Lem closed after its open by the task's acts
        `acts` (`log.let_go`), whatever window shows it again: agterm's close is undoable."""
        if opened is not None and log.let_go(acts, opened.session):
            return None
        return self.carries(opened, now)

    def to(self, opened: Open | None) -> str | None:
        """The pane a line to the agent of the session `opened` goes to, `SESSION:PANE` with
        the session's id as the read gave it: the open's stable token when it names one, which
        agterm finds when it sends, else the side; None when the read cannot place it."""
        pane = self.pane(opened.session) if opened else None
        side = self.side(opened)
        if opened is None or pane is None or side is None:
            return None
        held = opened.pane_id or side
        return f"{pane.id}:{held}"


class Unlisted(Refusal):
    """agterm gave no list of its sessions: the call got no answer in its time, or agterm
    refused it, in the words `said`. A command says so, and the way on is to run it again; a
    duty of the board server says it in words of its own, as it runs again by itself
    (`board/duties/runner.py`). Neither says that agterm does not run: Lem runs inside it."""

    def __init__(self, said: str) -> None:
        """Keep agterm's words, and the refusal of a command."""
        super().__init__(
            "terminal",
            f"agterm gave no list of its sessions: {said}",
            "the owner runs this again",
        )
        self.said = said


class Unmarked(Refusal):
    """agterm listed the session `session` with no selected mark, so Lem cannot tell whether
    the owner looks at it: a close refuses it before any record and any close."""

    def __init__(self, session: str) -> None:
        """Name the session, and the refusal of a close."""
        super().__init__(
            "terminal",
            f"agterm gave no selected mark for the session {session}, so Lem cannot tell "
            "whether the owner looks at it, and it stays open",
            "the owner closes the session himself once he is done with it",
        )
        self.session = session


def marked(pane: Pane | None, session: str) -> Pane | None:
    """The pane of `session` as the terminal listed it, None when it did not; refused when
    the terminal gave no selected mark for it."""
    if pane is not None and pane.selected is None:
        raise Unmarked(session)
    return pane


def panes_of(terminal: Terminal) -> dict[str, Pane]:
    """The sessions of `terminal` by id in capitals; refused when the terminal cannot say."""
    panes = terminal.sessions()
    if isinstance(panes, Unreadable):
        raise Unlisted(panes.why)
    return {pane.id.upper(): pane for pane in panes}


def side_in(pane: Pane | None, opened: Open) -> Side | None:
    """The pane of the session `opened`, as the read listed it (`pane`), that its task's agent
    runs in now: the one that holds the open's stable token, when the open names one, else the
    main pane; None when no pane holds that token, and for an open of the right pane that names
    none."""
    if opened.pane_id is None:
        return LEFT if opened.pane == LEFT else None
    return slot_of(pane, opened.pane_id)


def slot_of(pane: Pane | None, token: str) -> Side | None:
    """The side, left or right, of the pane of the session `pane`, as a read listed it, that
    holds the stable token `token` now; None when none does, or the read listed no session."""
    if pane is None:
        return None
    held: tuple[tuple[Side, str | None], ...] = (
        (LEFT, pane.left),
        ("right", pane.right),
    )
    return next((side for side, found in held if found == token), None)


def listed(here: Here) -> dict[str, Pane]:
    """The terminal's sessions by id in capitals; refused when the terminal cannot say."""
    return panes_of(here.ports.terminal)


def grounds_of(terminal: Terminal) -> dict[str, Foreground]:
    """The program in each main pane of the command's window, by the session's id in
    capitals."""
    found = terminal.foregrounds()
    return {key.upper(): words for key, words in found.items()}


def look(here: Here) -> Seen:
    """The terminal's sessions and their programs in every open window of this Mac, now, from
    one read of the terminal of `here` (`look_at`)."""
    return look_at(here.ports.terminal)


def look_at(terminal: Terminal) -> Seen:
    """The sessions of `terminal` and their programs in every open window of this Mac, now,
    from one read; refused when the list of windows or a window's tree cannot be read."""
    found = terminal.listing()
    if isinstance(found, Unreadable):
        raise Unlisted(found.why)
    return Seen(
        panes={pane.id.upper(): pane for pane in found.panes},
        grounds={key.upper(): words for key, words in found.grounds.items()},
        splits={key.upper(): words for key, words in found.splits.items()},
    )
