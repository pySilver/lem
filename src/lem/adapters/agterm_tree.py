"""agterm's tree, as `agtermctl tree --json` prints it: the workspaces and their sessions, each
with what Lem reads of it (the forms read in agterm's reference and its tree on 2026-11-21 and
2026-11-23).

A session's `foreground` is the argv of its main pane's program, left out while a shell holds the
pane; `realized` is false while agterm has not drawn the pane; `surfaces` name its panes, the left
one a message reaches. A session attached from another Mac names that Mac's ssh destination in
`remoteHost` and its id there in `remoteSessionID` (the second is in no reference: read in the
strings of agterm's app on 2026-11-27, beside `remoteHost` in the node's keys). A session with no
`active` key has no selected mark (`None`), never "not selected": agterm gave `active` on 70 of 70
sessions (`agtermctl tree --json`, read 2026-12-10), and the stand-in of the tests writes none on
`session new`; each close refuses such a session (`app/sessions/seen.py`, `Unmarked`). The pages in
a session's overlay slots are `htmlOverlays`, each with its page id (`id`); a session another Mac
presents names it in `presenters` (`presenter: true`), and a page opened over it there is listed
here with `remote: true` (agterm's reference, "tree" and "Remote sessions"; read on the Mac mini's
tree on 2026-12-04). A session's overlay of any kind, a page or a program, shown or hidden, makes
`overlay` true; a pane's overlay leaves it false and names its pane in `paneOverlays`; a hidden
overlay names its slot (`session`, or a pane's) in `hiddenOverlays` (read in this Mac's tree with
agterm 0.46.1 on 2026-12-12, `probe-overlay.md` of the task lem-shows-a-progress-bar). Keys Lem
does not read are read past.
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
        """The session as the port gives it."""
        return Pane(
            id=self.id,
            name=self.name or "",
            cwd=self.cwd,
            workspace=self.workspace,
            selected=self.active,
            left=self.surface(LEFT),
        )

    def held(self) -> Held:
        """The session as the port's read of every window gives it: its name, and the program
        in its left and right panes by the stable token each holds."""
        tokens = {
            one.pane: self.ground(side)
            for side in SIDES
            for one in self.surfaces
            if one.kind == side and one.pane
        }
        return Held(id=self.id, name=self.name, tokens=tokens)

    def ground(self, side: Side = "left") -> Foreground:
        """The program in the pane `side`, the main pane (`foreground`) or the split one
        (`splitForeground`); empty for a shell or a split that is not there, None while the
        session is not drawn."""
        shown = self.foreground if side == "left" else self.split_foreground
        if shown:
            return shown
        return None if self.realized is False else ()

    def surface(self, side: Side = "left") -> str:
        """The id of the pane `side`, whose mailbox a message reaches, else the side's name."""
        found = [one.pane for one in self.surfaces if one.kind == side]
        return next((pane for pane in found if pane), side)

    def slot(self, pane: str) -> Side | None:
        """The pane, left or right, whose stable token (`paneID`) is `pane` now: the token
        follows its terminal through a swap and a promotion, the side does not (agterm's
        reference, "tree", read on 2026-12-11); None when no left or right pane holds it."""
        held = {one.kind for one in self.surfaces if one.pane == pane}
        return next((side for side in SIDES if side in held), None)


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
