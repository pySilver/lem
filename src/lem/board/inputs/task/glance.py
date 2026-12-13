"""The overview that opens a tab of the task's panel (criterion 1 of
`docs/plans/2026-12-13-each-tab-opens-with-an-overview.md`): a verdict line, a short strip of
steps, the exceptions in view, and the details in one closed fold. The tabs Checks and review,
Timeline and Criteria and decisions each fill it with their own facts, from the task's record
when the board draws the page, and `templates/task/glance.html` (`glance`) draws it in one look.

A command's long last line has a fold of its own (`LastLine`, criterion 9): the text whole, as
the record has it, which the page escapes and wraps and never cuts."""

from lem.board.inputs.parts import Input, Link, Row
from lem.board.inputs.text import Icon, Inline, Look, Plain
from lem.board.inputs.waits import Reasons


class Step(Input, frozen=True, kw_only=True):
    """One step of the strip: its words (`Review round 2: clean`), the line under them (what
    it covered), its look (`done` for a step that went well, `bad`, `you`, `quiet` for one
    still to come) and its icon, and its hover."""

    label: Inline
    sub: Inline | None = None
    look: Look = "quiet"
    icon: Icon | None = None
    title: Plain | None = None


class Flag(Input, frozen=True, kw_only=True):
    """One exception in view under the verdict: its words, its look, and the row of the page it
    names (a decision's `dec-N`), which a click opens."""

    said: Inline
    look: Look = "bad"
    link: Link | None = None


class Fold(Input, frozen=True, kw_only=True):
    """The details, in one closed fold: its id, the words of its summary, how many things it
    holds, and its rows. Timeline's fold holds events, not rows: its template passes them as the
    body of the fold's macro (`templates/task/glance.html`, `fold`)."""

    id: Plain
    said: Plain
    count: int
    rows: tuple[Row, ...] = ()


class Glance(Input, frozen=True, kw_only=True):
    """The overview of a tab: its id, the look and icon of its verdict, the verdict line, the
    steps, the exceptions in view, a list of reasons in view (a proposal that is not green),
    and the fold of the details."""

    id: Plain
    look: Look
    icon: Icon
    verdict: Inline
    steps: tuple[Step, ...] = ()
    flags: tuple[Flag, ...] = ()
    reasons: Reasons | None = None
    fold: Fold | None = None


class LastLine(Input, frozen=True, kw_only=True):
    """A command's last line in a closed fold: the words of its summary (`Last line, 3,729
    characters`) and the text whole, which the page prints escaped in a block that wraps."""

    said: Plain
    text: Plain
