"""`lines/SESSION.PANE.json`: the lines of an open that wait for the owner in one pane of a
session of agterm, before any task of the request exists
(`docs/plans/2026-12-13-shape-question-waits-on-the-board.md`, "How it works").

Three lines of `/lem new` wait so: the ask in his words for a ticket in a project with no tracker
(step 1 of "Open the task", kind `ask`), "Shape SLUG here or in a new session? (here/new)" (step
2, kind `place`) and "Which task is NAME? Name the task, or say no order." (step 3, kind `order`,
one for each name). The session asks a later step's line only after the earlier lines have their
answer, so a line of a later step takes off each line of an earlier step (`PaneLines.added`), and
a line takes the place of the line of the same kind for the same request and name. The short
words of each kind (`OpenLine.short`) are the ones the board's row and `lem waiting` say.

The record keeps the session's name as agterm gave it at the write, so that a row still names the
session when agterm gives no list (decision 10 of the plan), and the conversation of the agent that
asked the lines (`PaneLines.conversation`), so that a new conversation in the pane takes them off:
a `/clear`, or the agent started again there (`hooks/open_lines.py`).
"""

from types import MappingProxyType
from typing import Literal

from msgspec.structs import replace

from lem.records.base import Frozen, Moment

# The kinds of line, by the step of the open that asks it.
type LineKind = Literal["ask", "place", "order"]
STEPS: MappingProxyType[LineKind, int] = MappingProxyType(
    {
        "ask": 1,
        "place": 2,
        "order": 3,
    }
)
SHORT: MappingProxyType[LineKind, str] = MappingProxyType(
    {
        "ask": "your ask in your words?",
        "place": "here or new?",
        "order": "which task is {order}?",
    }
)


class LineOf(Frozen, frozen=True, kw_only=True):
    """Which line: its kind, the request it is of (the slug for `place` and `order`, the
    ticket for `ask`), and the name an order line asks about."""

    kind: LineKind
    request: str
    order: str | None = None

    def asked(self, line: str, at: Moment) -> OpenLine:
        """This line, as the session asked it in the words `line` at the moment `at`."""
        return OpenLine(
            kind=self.kind, request=self.request, order=self.order, line=line, at=at
        )


class OpenLine(LineOf, frozen=True, kw_only=True):
    """One line that waits: which line it is, the line as the session asked it, and the
    moment it was written."""

    line: str
    at: Moment

    def short(self) -> str:
        """The short words of the line: "here or new?", "which task is NAME?" or "your ask in
        your words?"."""
        return SHORT[self.kind].format(order=self.order)

    def same(self, which: LineOf) -> bool:
        """Whether this line is the line `which` names."""
        return (self.kind, self.request, self.order) == (
            which.kind,
            which.request,
            which.order,
        )


class PaneLines(Frozen, frozen=True, kw_only=True):
    """The lines that wait in one pane: the agterm session's id, the pane's stable token
    (`AGTERM_PANE_ID`), the session's name as agterm gave it at the newest write that read it
    (None when agterm gave none), the conversation of the agent that asked them (Claude Code's
    session id, or `codex:` and the Codex thread's, as `app/sessions/identity.current` names it;
    None when its shell names none), and the lines, oldest first."""

    session: str
    pane: str
    name: str | None = None
    conversation: str | None = None
    lines: tuple[OpenLine, ...] = ()

    def added(self, line: OpenLine) -> PaneLines:
        """These lines with `line`: each line of an earlier step goes, and so does the line of
        the same kind for the same request and name, which `line` replaces."""
        step = STEPS[line.kind]
        kept = tuple(
            each
            for each in self.lines
            if STEPS[each.kind] >= step and not each.same(line)
        )
        return replace(self, lines=(*kept, line))

    def without(self, which: LineOf) -> PaneLines:
        """These lines with the line `which` names taken off."""
        kept = tuple(each for each in self.lines if not each.same(which))
        return replace(self, lines=kept)

    def since(self) -> Moment | None:
        """The moment of the newest line, None when none waits."""
        return max((each.at for each in self.lines), default=None)
