"""What the terminal shows of the sessions now, read once for a command: each session by its id
in capitals, the program in its main pane, and whether a session still carries its task (an
agent runs in the pane its open names, the terminal does not know yet, or it opened under a
minute ago: `agents.live`). The programs of the split panes on the right are read only when an
open names that pane, as only the owner's own session of a here shape can. The pane an open names
is the one its stable token is in now (`side_of`): agterm moves a terminal from the right to the
left when the left one's shell exits, and both ways at a swap."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.sessions import agents
from lem.kernel.errors import Refusal
from lem.ports.terminal import LEFT, Pane, Unreadable

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import datetime

    from lem.app.sessions.acts import Open
    from lem.app.sessions.here import Here
    from lem.ports.terminal import Foreground, Side, Terminal


@dataclass(frozen=True, kw_only=True, slots=True)
class Seen:
    """The terminal's sessions and their main panes' programs, by id in capitals, and the
    terminal, which gives a split pane's program when one is asked for."""

    panes: dict[str, Pane]
    grounds: dict[str, Foreground]
    terminal: Terminal | None = None

    def pane(self, session: str) -> Pane | None:
        """The session `session`, when the terminal lists it."""
        return self.panes.get(session.upper())

    def ground(self, session: str, side: Side = "left") -> Foreground:
        """The program in the session's pane `side`, None when it is not known."""
        if side == "left":
            return self.grounds.get(session.upper())
        if self.terminal is None:
            return None
        return grounds_of(self.terminal, side).get(session.upper())

    def side(self, opened: Open) -> Side:
        """The pane of the session `opened` its task's agent runs in now (`side_of`)."""
        return opened.pane if self.terminal is None else side_of(self.terminal, opened)

    def carries(self, opened: Open | None, now: datetime) -> Pane | None:
        """The pane of the session `opened` while it still carries its task, else None."""
        pane = self.pane(opened.session) if opened else None
        if opened is None or pane is None:
            return None
        ground = self.ground(opened.session, self.side(opened))
        alive = agents.live(ground, listed=True, opened=opened.at, now=now)
        return pane if alive else None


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


def side_of(terminal: Terminal, opened: Open | None) -> Side:
    """The pane of the session `opened` that its task's agent runs in now: the pane that holds
    the open's stable token, when the open names one and a pane of the session holds it, else
    the pane the open names; the left pane for no open."""
    if opened is None:
        return LEFT
    if opened.pane_id is None:
        return opened.pane
    found = terminal.slot(opened.session, opened.pane_id)
    return opened.pane if found is None else found


def program_of(
    terminal: Terminal, grounds: Mapping[str, Foreground], opened: Open
) -> Foreground:
    """The program in the pane of the session `opened` that its task's agent runs in now
    (`side_of`): its main pane's from `grounds`, the main panes' programs by session id in
    capitals; its split pane's from the terminal, in the command's window."""
    key = opened.session.upper()
    side = side_of(terminal, opened)
    if side == LEFT:
        return grounds.get(key)
    return grounds_of(terminal, side).get(key)


def listed(here: Here) -> dict[str, Pane]:
    """The terminal's sessions by id in capitals; refused when the terminal cannot say."""
    return panes_of(here.ports.terminal)


def grounds_of(terminal: Terminal, side: Side = "left") -> dict[str, Foreground]:
    """The program in each session's pane `side`, the main pane unless named, by the
    session's id in capitals."""
    found = terminal.foregrounds(side)
    return {key.upper(): words for key, words in found.items()}


def look(here: Here) -> Seen:
    """The terminal's sessions and their programs, now, from one read of the terminal;
    refused when the terminal cannot say."""
    terminal = here.ports.terminal
    found = terminal.listing()
    if isinstance(found, Unreadable):
        raise Unlisted(found.why)
    panes = {pane.id.upper(): pane for pane in found.panes}
    grounds = {key.upper(): words for key, words in found.grounds.items()}
    return Seen(panes=panes, grounds=grounds, terminal=terminal)
