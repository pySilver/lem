"""The `Terminal` port: the sessions of agterm.

A session Lem opens never takes the focus, and a companion opens beside its session; only the
owner's own act selects one. A page Lem shows in a session's overlay takes no focus either. A
list that could not be read is `Unreadable`, never an empty list: the session guard tells the two
apart.
"""

from typing import TYPE_CHECKING, Literal, Protocol

import msgspec

from lem.ports.terminal_pages import TerminalPages
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Mapping


class Pane(Frozen, frozen=True, kw_only=True):
    """A session of the terminal: its id, name, folder, workspace, whether it is the one
    the owner looks at, None when the terminal gave no mark for it, and the ids of its left and
    right panes, each the stable token that pane holds now, which a line reaches (None when the
    read did not give it)."""

    id: str
    name: str
    cwd: str | None = None
    workspace: str | None = None
    selected: bool | None = False
    left: str | None = None
    right: str | None = None


class Unreadable(Frozen, frozen=True, kw_only=True):
    """The list of sessions could not be read, and why."""

    why: str


class Listing(Frozen, frozen=True, kw_only=True):
    """Every session of every open window of this Mac's own sessions, with the program in its
    main pane (`grounds`) and in its right one (`splits`) by its id, from one read of the
    terminal, so that all say the same moment. A pane's side is where its stable token is now
    (`Pane.left`, `Pane.right`), so no reader asks the terminal again."""

    panes: tuple[Pane, ...]
    grounds: dict[str, Foreground]
    splits: dict[str, Foreground] = msgspec.field(default_factory=dict)


class Held(Frozen, frozen=True, kw_only=True):
    """A session of any open window of this Mac's own sessions: its id, its name (None when the
    terminal gave none), and the program in each of its panes, left and right, by the stable
    token that pane holds now (`AGTERM_PANE_ID`), as `Listing.grounds` gives a main pane's, and
    the side each token is in now (`sides`)."""

    id: str
    name: str | None = None
    tokens: dict[str, Foreground]
    sides: dict[str, Side] = msgspec.field(default_factory=dict)


class Opening(Frozen, frozen=True, kw_only=True):
    """A session to open: its name, folder and command, its workspace, and the session it is a
    companion of. The command's words run joined by spaces in the owner's login shell, so a
    harness's launch line is one word of it."""

    name: str
    cwd: str
    command: tuple[str, ...]
    workspace: str | None = None
    companion_of: str | None = None


type Mark = Literal["working", "waiting", "done", "stopped", "none"]
type ShowMode = Literal["overlay", "companion", "browser"]
# The words of the program in a pane of a session: empty for a shell that holds it, None while
# the terminal has not drawn the pane.
type Foreground = tuple[str, ...] | None
# A pane of a session: the main one on the left, the split one on the right. A task's session
# runs its agent in the left pane; the owner's own session may shape a task in either.
type Side = Literal["left", "right"]
LEFT: Side = "left"


class TerminalSessions(Protocol):
    """The sessions: list, open, close, a line to a pane of one (the left pane unless named) and
    whether it still waits there unread (both find the session in any window of this Mac's own
    sessions; the second takes the session as a read of the terminal just gave it, `seen`, to
    look it up no more), its mark, its name."""

    def sessions(self) -> tuple[Pane, ...] | Unreadable: ...
    def open(self, opening: Opening) -> str: ...
    def close(self, session: str, *, when_unselected: bool) -> None: ...
    def tell(self, session: str, line: str, side: Side = LEFT) -> None: ...
    def waiting(
        self, session: str, line: str, side: Side = LEFT, seen: Pane | None = None
    ) -> bool: ...
    def mark(self, session: str, status: Mark) -> None: ...
    def rename(self, session: str, name: str) -> None: ...


class TerminalScreens(TerminalPages, Protocol):
    """A session's pages and panes. Selection is the owner's alone. `foregrounds` reads the
    command's window, `everywhere` looks across this Mac's windows, and `held` names the program
    at each stable token and the side it is in now. Outside the terminal the command has no
    session.
    """

    def show(self, session: str, url: str, mode: ShowMode) -> None: ...
    def select(self, session: str) -> None: ...
    def foregrounds(self, side: Side = LEFT) -> Mapping[str, Foreground]: ...
    def everywhere(self) -> Mapping[str, Foreground] | Unreadable: ...
    def held(self) -> tuple[Held, ...] | Unreadable: ...
    def here(self) -> str | None: ...


class Terminal(TerminalSessions, TerminalScreens, Protocol):
    """The whole port, the one read that gives the sessions of every open window of this Mac
    and the programs of their panes together (`listing`), for a look, a line to the pane
    `SESSION:PANE` a look named (`tell_pane`, PANE a side or a stable token, which the terminal
    finds when it sends), and the visible screen of the pane of a session that holds a stable
    token (`text`), a read that writes nothing into the pane."""

    def listing(self) -> Listing | Unreadable: ...
    def tell_pane(self, pane: str, line: str) -> None: ...
    def text(self, session: str, pane: str) -> str | Unreadable: ...
