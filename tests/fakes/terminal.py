"""`FakeTerminal`: the `Terminal` port over sessions a test holds, with every act recorded.

Only `select`, the owner's act, changes the selected session: one Lem opens never takes the focus.
`unreadable` makes the list unreadable, as an agterm that does not answer. A line told waits in
the mailbox of its session's pane (`sent`) until a test marks it `read`. A session's foreground is
its opening's command until a test sets another, its right split's program is in `splits`, else a
shell's, `slots` puts each stable pane token in a pane, and `caller` is the command's session. A
page in a session's overlay stays in `overlaid` by its page id until a test takes it off, as the
owner closes it; `presenting` names the sessions another Mac presents. `panes` are the sessions of
the command's window, `elsewhere` the programs of the other windows' sessions, which only
`listing`, `everywhere` and `held` read. `listing` and `held` give each session each token of
`slots` in the pane it is in, and `held` its program (the foreground on the left, the split's on
the right), and no name to a session of `elsewhere`. `tell_pane` tells a line to the side its
token is in by `slots`.
`select_calls` and `close_calls` hold each call as it comes, before any check of its session;
`closed` only the sessions a close removed: a close of a selected session with `when_unselected`,
or of one with no selected mark (`selected=None`), as the agterm adapter keeps it, removes nothing.
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from msgspec.structs import replace

# The modules, not their `Load` and `Listing`: a criterion's test laid over a base whose port has
# neither still imports this fake, and fails on what the base does.
from lem.ports import terminal, terminal_pages
from lem.ports.faults import Unanswered
from lem.ports.terminal import Foreground, Mark, Opening, Pane, ShowMode, Unreadable

if TYPE_CHECKING:
    # Only for the types: a criterion's test laid over a base whose port has no `Side` still
    # imports this fake.
    from lem.ports.terminal import Side


@dataclass
class FakeTerminal:
    """Sessions, and what Lem did to them."""

    panes: dict[str, Pane] = field(default_factory=dict)
    openings: list[Opening] = field(default_factory=list)
    told: list[tuple[str, str]] = field(default_factory=list)
    marks: dict[str, Mark] = field(default_factory=dict)
    shown: list[tuple[str, str, ShowMode]] = field(default_factory=list)
    closed: list[str] = field(default_factory=list)
    unreadable: str | None = None
    read: set[tuple[str, str]] = field(default_factory=set)
    grounds: dict[str, Foreground] = field(default_factory=dict)
    caller: str | None = None
    overlaid: dict[str, list[str]] = field(default_factory=dict)
    pages_opened: list[tuple[str, str]] = field(default_factory=list)
    presenting: set[str] = field(default_factory=set)
    elsewhere: dict[str, Foreground] = field(default_factory=dict)
    select_calls: list[str] = field(default_factory=list)
    close_calls: list[tuple[str, bool]] = field(default_factory=list)
    # The load of a page in an overlay by its page id: `loaded` unless the test sets another.
    loads: dict[str, terminal_pages.Load] = field(default_factory=dict)
    # Each line told, with the pane of the session it went to.
    sent: list[tuple[str, str, Side]] = field(default_factory=list)
    splits: dict[str, Foreground] = field(default_factory=dict)
    # The pane each stable pane token is in now, which a test moves as agterm does at a swap.
    slots: dict[str, Side] = field(default_factory=dict)

    def known(self, session: str) -> Pane:
        """The session `session`, or the fault agtermctl gives for one that is gone."""
        if session not in self.panes:
            raise Unanswered("agtermctl", f"no session {session}")
        return self.panes[session]

    def sessions(self) -> tuple[Pane, ...] | Unreadable:
        if self.unreadable is not None:
            return Unreadable(why=self.unreadable)
        return tuple(self.panes.values())

    def open(self, opening: Opening) -> str:
        if opening.companion_of is not None:
            self.known(opening.companion_of)
        session = f"session-{len(self.openings) + 1}"
        self.openings.append(opening)
        self.panes[session] = Pane(
            id=session, name=opening.name, cwd=opening.cwd, workspace=opening.workspace
        )
        self.grounds[session] = opening.command
        return session

    def close(self, session: str, *, when_unselected: bool) -> None:
        self.close_calls.append((session, when_unselected))
        pane = self.known(session)
        if when_unselected and pane.selected is not False:
            return
        del self.panes[session]
        self.closed.append(session)

    def tell_pane(self, pane: str, line: str) -> None:
        """A line to `SESSION:PANE`, PANE a side or a token of `slots`, told as `tell` tells
        it to the side the token is in; the fault agtermctl gives for a token no pane holds."""
        session, _, held = pane.partition(":")
        side = self.slots.get(held)
        if held in {"left", "right"}:
            side = "right" if held == "right" else "left"
        if side is None:
            raise Unanswered("agtermctl", f"no pane {held} in the session {session}")
        self.tell(session, line, side)

    def tell(self, session: str, line: str, side: Side = "left") -> None:
        """A line to the session's pane `side`, in the command's window or in another
        (`elsewhere`)."""
        if session not in self.elsewhere:
            self.known(session)
        self.told.append((session, line))
        self.sent.append((session, line, side))

    def waiting(
        self, session: str, line: str, side: Side = "left", seen: Pane | None = None
    ) -> bool:
        """Whether the line still waits in the mailbox of the session's pane `side`, in any
        window; `seen`, the session as a list gave it, changes nothing here."""
        if session not in self.elsewhere:
            self.known(session)
        told = (session, line)
        return (session, line, side) in self.sent and told not in self.read

    def mark(self, session: str, status: Mark) -> None:
        self.known(session)
        self.marks[session] = status

    def rename(self, session: str, name: str) -> None:
        self.panes[session] = replace(self.known(session), name=name)

    def show(self, session: str, url: str, mode: ShowMode) -> None:
        self.known(session)
        self.shown.append((session, url, mode))

    def select(self, session: str) -> None:
        self.select_calls.append(session)
        self.known(session)
        for name, pane in self.panes.items():
            self.panes[name] = replace(pane, selected=name == session)

    def foregrounds(self, side: Side = "left") -> dict[str, Foreground]:
        if side == "right":
            return {session: self.splits.get(session, ()) for session in self.panes}
        return {session: self.grounds.get(session) for session in self.panes}

    def listing(self) -> terminal.Listing | Unreadable:
        """The sessions and their programs as `sessions` and `foregrounds` give them, so a
        test that sets either sets this read too, and the sessions of `elsewhere`; each with
        the tokens of `slots` in its panes."""
        panes = self.sessions()
        if isinstance(panes, Unreadable):
            return panes
        there = {
            key: ground
            for key, ground in self.elsewhere.items()
            if key not in self.panes
        }
        others = tuple(Pane(id=key, name="") for key in there)
        return terminal.Listing(
            panes=tuple(map(self.placed, (*panes, *others))),
            grounds={**self.foregrounds(), **there},
            splits={
                **self.foregrounds("right"),
                **{key: self.splits.get(key, ()) for key in there},
            },
        )

    def placed(self, pane: Pane) -> Pane:
        """`pane` with the tokens of `slots` in its left and right panes."""
        by_side = {side: token for token, side in self.slots.items()}
        left = by_side.get("left", pane.left)
        return replace(pane, left=left, right=by_side.get("right", pane.right))

    def everywhere(self) -> dict[str, Foreground] | Unreadable:
        if self.unreadable is not None:
            return Unreadable(why=self.unreadable)
        return {**self.foregrounds(), **self.elsewhere}

    def held(self) -> tuple[terminal.Held, ...] | Unreadable:
        if self.unreadable is not None:
            return Unreadable(why=self.unreadable)
        lefts = self.foregrounds()
        rights = self.foregrounds("right")
        here = tuple(
            terminal.Held(
                id=session,
                name=pane.name or None,
                tokens={
                    token: lefts[session] if side == "left" else rights[session]
                    for token, side in self.slots.items()
                },
                sides=dict(self.slots),
            )
            for session, pane in self.panes.items()
        )
        there = tuple(
            terminal.Held(
                id=session,
                tokens={
                    token: ground if side == "left" else self.splits.get(session, ())
                    for token, side in self.slots.items()
                },
                sides=dict(self.slots),
            )
            for session, ground in self.elsewhere.items()
            if session not in self.panes
        )
        return (*here, *there)

    def text(self, session: str, pane: str) -> str | Unreadable:
        """An empty visible screen, as for a token no pane holds: a test that reads one sets
        its own."""
        self.known(session)
        return ""

    def here(self) -> str | None:
        return self.caller

    def overlay(self, session: str, url: str) -> str:
        self.known(session)
        self.pages_opened.append((session, url))
        page = f"page-{len(self.pages_opened)}"
        self.overlaid.setdefault(session, []).append(page)
        return page

    def overlays(self, session: str) -> tuple[str, ...] | Unreadable:
        if self.unreadable is not None:
            return Unreadable(why=self.unreadable)
        self.known(session)
        return tuple(self.overlaid.get(session, ()))

    def load(self, session: str, page: str) -> terminal_pages.Load | Unreadable | None:
        shown = self.overlays(session)
        if isinstance(shown, Unreadable):
            return shown
        if page not in shown:
            return None
        return self.loads.get(page, terminal_pages.Load(state="loaded"))

    def close_overlay(self, session: str, page: str) -> None:
        shown = self.overlaid.get(self.known(session).id, [])
        if page in shown:
            shown.remove(page)

    def presented(self, session: str) -> bool:
        self.known(session)
        return session in self.presenting
