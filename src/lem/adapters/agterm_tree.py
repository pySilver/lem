"""agterm's tree as `agtermctl tree --json` prints it: the workspaces and their sessions, with what
Lem reads of each (agterm's reference and tree, 2026-11-21 and 2026-11-23). A shell in the main
pane leaves out `foreground`. A session with no `active` key has no selected mark, never
"not selected", so each close refuses it (`app/sessions/seen.py`); all 70 sessions in the tree
on 2026-12-10 had the key.

`remoteHost` and `remoteSessionID` name the other Mac and the session there (agterm app strings,
2026-11-27). `presenters` names the Mac that presents a session, and a page opened over it there
has `remote: true` in `htmlOverlays` (agterm reference and Mac mini tree, 2026-12-04).

`overlay` is true for a session's page or program, shown or hidden. A pane's overlay is in
`paneOverlays`, and a hidden one names its slot in `hiddenOverlays` (agterm 0.46.1 tree,
`probe-overlay.md`, 2026-12-12).
"""

import msgspec

from lem.adapters.agterm_ctl import TOOL
from lem.adapters.agterm_overlays import Presenters, Shown
from lem.ports.faults import Unanswered
from lem.ports.terminal import LEFT, Foreground, Held, Pane, Side

# The panes of a session a task's agent runs in; agterm's scratch pane and overlays are none.
SIDES: tuple[Side, ...] = (LEFT, "right")


class Surface(msgspec.Struct, frozen=True, kw_only=True):
    """A pane of a session: its kind and its id."""

    kind: str = ""
    pane: str | None = msgspec.field(default=None, name="paneID")


class Node(msgspec.Struct, frozen=True, kw_only=True):
    """A session of the tree, with the id of its workspace."""

    id: str
    name: str | None = None
    cwd: str | None = None
    active: bool | None = None
    foreground: tuple[str, ...] | None = None
    realized: bool | None = None
    surfaces: tuple[Surface, ...] = ()
    workspace: str = ""
    remote_host: str | None = msgspec.field(default=None, name="remoteHost")
    remote_session: str | None = msgspec.field(default=None, name="remoteSessionID")
    pages: tuple[Shown, ...] | None = msgspec.field(default=None, name="htmlOverlays")
    presenters: Presenters | None = None
    overlay: bool = False
    hidden_overlays: tuple[str, ...] = msgspec.field(default=(), name="hiddenOverlays")
    pane_overlays: tuple[str, ...] = msgspec.field(default=(), name="paneOverlays")
    # The program of the split pane on the right, as `foreground` is the main pane's (agterm's
    # reference, "tree", read on 2026-12-11).
    split_foreground: tuple[str, ...] | None = msgspec.field(
        default=None, name="splitForeground"
    )

    def pane(self) -> Pane:
        """The session as the port gives it, with the ids of its left and right panes."""
        return Pane(
            id=self.id,
            name=self.name or "",
            cwd=self.cwd,
            workspace=self.workspace,
            selected=self.active,
            left=self.surface(LEFT),
            right=self.surface("right"),
        )

    def held(self) -> Held:
        """The session as the port's read of every window gives it: its name, and the program
        in its left and right panes by the stable token each holds, and the side of each."""
        sides = self.sides()
        tokens = {token: self.ground(side) for token, side in sides.items()}
        return Held(id=self.id, name=self.name, tokens=tokens, sides=sides)

    def sides(self) -> dict[str, Side]:
        """The side, left or right, of each stable token (`paneID`) a pane of the session
        holds now."""
        return {
            one.pane: side
            for side in SIDES
            for one in self.surfaces
            if one.kind == side and one.pane
        }

    def ground(self, side: Side = "left") -> Foreground:
        """The program in the pane `side`, the main pane (`foreground`) or the split one
        (`splitForeground`); empty for a shell or a split that is not there, None while the
        session is not drawn."""
        shown = self.foreground if side == "left" else self.split_foreground
        if shown:
            return shown
        return None if self.realized is False else ()

    def surface(self, side: Side = "left") -> str:
        """The id of the pane `side`, the stable token it holds now, whose mailbox a message
        reaches, else the side's name. The token follows its terminal through a swap and a
        promotion, the side does not (agterm's reference, "tree", read on 2026-12-11)."""
        found = [one.pane for one in self.surfaces if one.kind == side]
        return next((pane for pane in found if pane), side)


class Space(msgspec.Struct, frozen=True, kw_only=True):
    """A workspace and its sessions."""

    id: str
    sessions: tuple[Node, ...] = ()


class Tree(msgspec.Struct, frozen=True, kw_only=True):
    """The workspaces of the window agterm answered for."""

    workspaces: tuple[Space, ...] = ()


class Found(msgspec.Struct, frozen=True, kw_only=True):
    """The result of `tree --json`."""

    tree: Tree


class Answer(msgspec.Struct, frozen=True, kw_only=True):
    """`tree --json`'s answer: `{"result": {"tree": ...}}`."""

    found: Found = msgspec.field(name="result")


def nodes_of(printed: str) -> tuple[Node, ...]:
    """Every session of the tree, each with its workspace's id; `Unanswered` for an answer
    that holds no tree."""
    try:
        answer = msgspec.json.decode(printed, type=Answer)
    except msgspec.DecodeError as error:
        raise Unanswered(TOOL, f"tree --json printed no tree ({error})") from error
    spaces = answer.found.tree.workspaces
    return tuple(
        msgspec.structs.replace(node, workspace=space.id)
        for space in spaces
        for node in space.sessions
    )
