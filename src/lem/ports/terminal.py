"""The `Terminal` port: the sessions of agterm (the design's part 4).

A session Lem opens never takes the focus, and a companion opens beside its session; only the
owner's own act selects one. A page Lem shows in a session's overlay takes no focus either. A
list that could not be read is `Unreadable`, never an empty list: the session guard tells the two
apart (`surfaces.md` B).
"""

from typing import TYPE_CHECKING, Literal, Protocol

import msgspec

from lem.ports.terminal_pages import TerminalPages
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


class Pane(Frozen, frozen=True, kw_only=True):
    """A session of the terminal: its id, name, folder, workspace, and whether it is the one
    the owner looks at, None when the terminal gave no mark for it."""

    id: str
    name: str
    cwd: str | None = None
    workspace: str | None = None
    selected: bool | None = False


class Unreadable(Frozen, frozen=True, kw_only=True):
    """The list of sessions could not be read, and why."""

    why: str


class Opening(Frozen, frozen=True, kw_only=True):
    """A session to open: its name, folder and command, its workspace, and the session it is a
    companion of. The command's words run joined by spaces in the owner's login shell, so a
    harness's launch line is one word of it."""

    name: str
    cwd: str
    command: tuple[str, ...]
    workspace: str | None = None
    companion_of: str | None = None


class PickRow(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One choice in the terminal's picker."""

    row_id: str = msgspec.field(name="id")
    label: str
    subtitle: str


type Mark = Literal["working", "waiting", "done", "stopped", "none"]
type ShowMode = Literal["overlay", "companion", "browser"]
# The words of the program in a session's main pane: empty for a shell that holds it, None while
# the terminal has not drawn the pane.
type Foreground = tuple[str, ...] | None


class TerminalSessions(Protocol):
    """The sessions: list, open, close, a line to one and whether it still waits there unread,
    its mark, its name."""

    def sessions(self) -> tuple[Pane, ...] | Unreadable: ...
    def open(self, opening: Opening) -> str: ...
    def close(self, session: str, *, when_unselected: bool) -> None: ...
    def tell(self, session: str, line: str) -> None: ...
    def waiting(self, session: str, line: str) -> bool: ...
    def mark(self, session: str, status: Mark) -> None: ...
    def rename(self, session: str, name: str) -> None: ...


class TerminalScreens(TerminalPages, Protocol):
    """What a session shows: a page, the selected session (the owner's act only), a picker, the
    program in each session's main pane, of the command's window or of every window of this Mac
    (`everywhere`), and the session the command runs in, None outside the terminal; and a page
    the owner answers in its overlay (`TerminalPages`)."""

    def show(self, session: str, url: str, mode: ShowMode) -> None: ...
    def select(self, session: str) -> None: ...
    def picker(self, rows: tuple[PickRow, ...], cwd: Path) -> str | None: ...
    def foregrounds(self) -> Mapping[str, Foreground]: ...
    def everywhere(self) -> Mapping[str, Foreground] | Unreadable: ...
    def here(self) -> str | None: ...


class Terminal(TerminalSessions, TerminalScreens, Protocol):
    """The whole port."""
