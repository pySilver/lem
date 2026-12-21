"""The sessions of agterm for the `Terminal` port on agterm (`terminal_agterm`): the list, a close,
a line, a mark, a name, and what the tree says of each session's panes and mailbox. Each reads
the window of the command, but `listing`, `everywhere` and `held`, which read every open window of
this Mac's own sessions (agterm's `window list --json` and `tree --json --window ID`), and a line,
the read of a mailbox or a screen and a select (`tell`, `tell_pane`, `waiting`, `text`, and
`located` for `AgtermTerminal.select`), which reach a session the command's window does not hold
in every such window, so that the board server reaches a session in a second window.

A list agterm does not give is `Unreadable`, never an empty list; any other call it refuses is
`Unanswered`. A session is found by its id in no regard to case, as agterm prints ids in capitals
and a pane's environment may hold them in either.
"""

from typing import TYPE_CHECKING

from lem.adapters.agterm_ctl import TOOL, said
from lem.adapters.agterm_group_forms import Windows
from lem.adapters.agterm_reply import decoded
from lem.adapters.agterm_tree import Node, nodes_of
from lem.ports.faults import Unanswered
from lem.ports.terminal import (
    LEFT,
    Foreground,
    Held,
    Listing,
    Mark,
    Pane,
    Side,
    Unreadable,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

SESSION = "session"
TARGET = "--target"
JSON = "--json"
WINDOW = "--window"
TREE = ("tree", JSON)
# agterm's status glyph for each mark of the port (`session status`).
GLYPHS = (
    ("working", "active"),
    ("waiting", "blocked"),
    ("done", "completed"),
    ("stopped", "blocked"),
    ("none", "idle"),
)


class AgtermSessions:
    """The sessions of the command's window: list, close."""

    def __init__(self, environ: Mapping[str, str]) -> None:
        """Keep the environment the command started with: its PATH, socket and window."""
        self.environ = environ

    def nodes(self) -> tuple[Node, ...]:
        """Every session of the tree."""
        return nodes_of(said(self.environ, *TREE))

    def node(self, session: str) -> Node:
        """The session `session`, or `Unanswered` for one that is gone."""
        wanted = session.upper()
        found = (node for node in self.nodes() if node.id.upper() == wanted)
        known = next(found, None)
        if known is None:
            raise Unanswered(TOOL, f"no session {session}")
        return known

    def sessions(self) -> tuple[Pane, ...] | Unreadable:
        """Every session of agterm, or why it could not be read."""
        try:
            nodes = self.nodes()
        except Unanswered as unanswered:
            return Unreadable(why=unanswered.said)
        return tuple(node.pane() for node in nodes)

    def close(self, session: str, *, when_unselected: bool) -> None:
        """Close the session with agterm's undo, but, when told so, one the owner looks at or
        one agterm gives no selected mark for."""
        node = self.node(session)
        if when_unselected and node.active is not False:
            return
        said(self.environ, SESSION, "close", TARGET, node.id, "--undoable")


class AgtermMarks(AgtermSessions):
    """A session's mark and its name in agterm's sidebar."""

    def mark(self, session: str, status: Mark) -> None:
        """Set the session's glyph in agterm's sidebar."""
        target = self.node(session).id
        glyph = dict(GLYPHS)[status]
        said(self.environ, SESSION, "status", glyph, TARGET, target)

    def rename(self, session: str, name: str) -> None:
        """Name the session `name` in agterm's sidebar."""
        target = self.node(session).id
        said(self.environ, SESSION, "rename", name, TARGET, target)


class AgtermWindows(AgtermMarks):
    """What the trees of every open window of this Mac's own sessions say: each session with
    the programs of its panes (`listing`), each session's program in its main pane, each session
    with its name and the programs of its panes by their stable tokens, and one session found
    in any window."""

    def placed(self) -> tuple[tuple[str, Node], ...]:
        """Every session of every open window of this Mac's own sessions, each with the id of
        its window, a window that mirrors another Mac left out. `tree` reads one window only:
        the one of the command, or the one `--window` names."""
        printed = said(self.environ, "window", "list", JSON, window=False)
        listed = decoded(printed, Windows, "window list").found.windows
        return tuple(
            (one.id, node)
            for one in listed
            if one.open and one.remote is None
            for node in nodes_of(
                said(self.environ, *TREE, WINDOW, one.id, window=False)
            )
        )

    def windowed(self) -> tuple[Node, ...]:
        """Every session of every open window of this Mac's own sessions (`placed`)."""
        return tuple(node for _, node in self.placed())

    def listing(self) -> Listing | Unreadable:
        """Every session of every open window of this Mac's own sessions (`placed`), with the
        ids of its panes and the program in its main and its right pane, from one read; why,
        when the list of windows or the tree of one of them does not read."""
        try:
            nodes = self.windowed()
        except Unanswered as unanswered:
            return Unreadable(why=unanswered.said)
        return Listing(
            panes=tuple(node.pane() for node in nodes),
            grounds={node.id: node.ground() for node in nodes},
            splits={node.id: node.ground("right") for node in nodes},
        )

    def everywhere(self) -> dict[str, Foreground] | Unreadable:
        """The foreground of each session of every open window of this Mac's own sessions;
        why, when the list of windows or the tree of one of them does not read."""
        try:
            nodes = self.windowed()
        except Unanswered as unanswered:
            return Unreadable(why=unanswered.said)
        return {node.id: node.ground() for node in nodes}

    def held(self) -> tuple[Held, ...] | Unreadable:
        """Each session of every open window of this Mac's own sessions, with its name and the
        program in the pane of each stable token; why, when the list of windows or the tree of
        one of them does not read."""
        try:
            nodes = self.windowed()
        except Unanswered as unanswered:
            return Unreadable(why=unanswered.said)
        return tuple(node.held() for node in nodes)

    def anywhere(self, session: str) -> Node:
        """The session `session` in the command's window, else in any open window of this
        Mac's own sessions; `Unanswered` for one that is in none."""
        return self.located(session)[0]

    def located(self, session: str) -> tuple[Node, str | None]:
        """The session `session` in the command's window, with no window's id, else in any
        open window of this Mac's own sessions, with the id of its window; `Unanswered` for
        one that is in none."""
        try:
            return self.node(session), None
        except Unanswered:
            wanted = session.upper()
        found = (
            (node, window)
            for window, node in self.placed()
            if node.id.upper() == wanted
        )
        known = next(found, None)
        if known is None:
            raise Unanswered(TOOL, f"no session {session} in any window")
        return known


class AgtermLooks(AgtermWindows):
    """What the tree says of each session beside the port's list: the program in a pane of it
    (the main one unless named) in the command's window, the visible screen of the pane that
    holds a stable token, a line to a pane of it and a line still in a pane's mailbox, found in
    any window."""

    def foregrounds(self, side: Side = LEFT) -> dict[str, Foreground]:
        """Each session's foreground: the words of the program in its pane `side`, empty for
        a shell that holds it, None while agterm has not drawn the pane."""
        return {node.id: node.ground(side) for node in self.nodes()}

    def tell(self, session: str, line: str, side: Side = LEFT) -> None:
        """Send `line` to the session's pane `side`, in any window, as mail that waits for its
        turn's end."""
        target = self.anywhere(session).id
        pane = f"{target}:{side}"
        said(self.environ, "msg", "send", line, "--to", pane, window=False)

    def tell_pane(self, pane: str, line: str) -> None:
        """Send `line` to the pane `pane`, `SESSION:PANE` as a look named it, as mail that
        waits for its turn's end: agterm finds the pane, in any window, when it sends, so a
        stable token reaches its terminal after a swap, and no tree is read for it."""
        said(self.environ, "msg", "send", line, "--to", pane, window=False)

    def text(self, session: str, pane: str) -> str | Unreadable:
        """The visible screen of the pane of `session` that holds the stable token `pane`, in
        any window: `session text` with no `--all`, so the scrollback is left out, and nothing
        is written into the pane; why, when agterm does not give it."""
        try:
            return self.screen(session, pane)
        except Unanswered as unanswered:
            return Unreadable(why=unanswered.said)

    def screen(self, session: str, pane: str) -> str:
        """The visible screen `text` reads: the window that holds the session is named when it
        is not the command's; `Unanswered` when agterm refuses, as for a token no pane holds."""
        node, window = self.located(session)
        placed = () if window is None else (WINDOW, window)
        return said(
            self.environ,
            SESSION,
            "text",
            TARGET,
            node.id,
            "--pane-id",
            pane,
            *placed,
            window=window is None,
        )

    def waiting(
        self, session: str, line: str, side: Side = LEFT, seen: Pane | None = None
    ) -> bool:
        """Whether `line` still waits in the mailbox of the session's pane `side`, in any
        window: `msg read`, which removes nothing. `seen` is the session as a read of the
        tree just gave it, whose panes need no `tree` again; with none, or one that names no
        such pane, the session is found in any window."""
        pane = target_of(seen, side) or surface_of(self, session, side)
        printed = said(
            self.environ, "msg", "read", "--as", pane, "--json", window=False
        )
        return line in printed


def surface_of(looks: AgtermLooks, session: str, side: Side) -> str:
    """The pane `side` of the session, `ID:PANE`, found in any window by `looks`."""
    node = looks.anywhere(session)
    return f"{node.id}:{node.surface(side)}"


def target_of(seen: Pane | None, side: Side) -> str | None:
    """The pane `side` of a session as a read of the tree gave it, `ID:PANE`; None when the
    read named no such pane."""
    if seen is None:
        return None
    pane = seen.left if side == LEFT else seen.right
    return None if pane is None else f"{seen.id}:{pane}"
