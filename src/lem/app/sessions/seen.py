"""What the terminal shows of the sessions now, read once for a command: each session by its id
in capitals, the program in its main pane, and whether a session still carries its task (an
agent runs in it, the terminal does not know yet, or it opened under a minute ago:
`agents.live`)."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.sessions import agents
from lem.kernel.errors import Refusal
from lem.ports.terminal import Pane, Unreadable

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.acts import Open
    from lem.app.sessions.here import Here
    from lem.ports.terminal import Foreground, Terminal


@dataclass(frozen=True, kw_only=True, slots=True)
class Seen:
    """The terminal's sessions and their main panes' programs, by id in capitals."""

    panes: dict[str, Pane]
    grounds: dict[str, Foreground]

    def pane(self, session: str) -> Pane | None:
        """The session `session`, when the terminal lists it."""
        return self.panes.get(session.upper())

    def ground(self, session: str) -> Foreground:
        """The program in the session's main pane, None when it is not known."""
        return self.grounds.get(session.upper())

    def carries(self, opened: Open | None, now: datetime) -> Pane | None:
        """The pane of the session `opened` while it still carries its task, else None."""
        pane = self.pane(opened.session) if opened else None
        if opened is None or pane is None:
            return None
        ground = self.ground(opened.session)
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


def listed(here: Here) -> dict[str, Pane]:
    """The terminal's sessions by id in capitals; refused when the terminal cannot say."""
    return panes_of(here.ports.terminal)


def grounds_of(terminal: Terminal) -> dict[str, Foreground]:
    """The program in each session's main pane, by the session's id in capitals."""
    found = terminal.foregrounds()
    return {key.upper(): words for key, words in found.items()}


def look(here: Here) -> Seen:
    """The terminal's sessions and their programs, now."""
    return Seen(panes=listed(here), grounds=grounds_of(here.ports.terminal))
