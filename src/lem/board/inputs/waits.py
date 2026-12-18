"""The view Waits for you, `/HOST/WORKSPACE/waits`: one row for each line of an open that waits
for the owner with no task, oldest first; then one row for each thing he does, a task's two
things or more in one stack, the most pressing first; then the tasks he parked.

The reasons a pull request is not green, which the merge row, the Overview, and Checks and review
each list, are `Reasons`.
"""

from lem.board.inputs.parts import Chip, Input, Link, When
from lem.board.inputs.text import Href, Icon, Inline, Look, Plain
from lem.board.inputs.ways import Go


class Reason(Input, frozen=True, kw_only=True):
    """A reason a pull request is not green: its head, what it is about, its lines under it, and
    the decision or breaker it names.
    """

    head: Inline
    about: Inline | None = None
    detail: tuple[Inline, ...] = ()
    ref: Link | None = None


class Reasons(Input, frozen=True, kw_only=True):
    """The list of the reasons, under its id (`wr-refund-line-on-receipt`), each folded open
    by its own id `{id}-r{n}`."""

    id: Plain
    rows: tuple[Reason, ...] = ()


class Wait(Input, frozen=True, kw_only=True):
    """One thing the owner does, why it waits and where he answers. Give the panel, status, marks,
    reasons and Inbox thread. At the Mac the verb can jump to a session. Through the door it can
    only open one the task lacks.
    """

    id: Plain
    kind: Plain
    look: Look
    icon: Icon
    verb: Inline
    href: Href
    go: Go | None = None
    since: When
    task: Plain
    state: Plain
    what: Inline | None = None
    sub: Inline | None = None
    marks: tuple[Chip, ...] = ()
    reasons: Reasons | None = None
    where: Inline
    inbox: Link | None = None


class LineRow(Input, frozen=True, kw_only=True):
    """A line that waits for the owner before a task opens. The session and pane token name it.
    Keep the request, exact question and wait time. Only a click at the Mac can bring up that
    session.
    """

    id: Plain
    key: Plain
    kind: Plain
    look: Look
    icon: Icon
    said: Plain
    line: Plain
    since: When
    where: Plain
    go: Go | None = None


class Stack(Input, frozen=True, kw_only=True):
    """The things of one task, in the place of its first: its slug and id, the look and icon
    of the first, its title, how many (`2 things`), the first's verb and the task's status's
    words, and each thing. A stack of one thing is that thing's row alone."""

    slug: Plain
    id: Plain
    look: Look
    icon: Icon
    title: Plain
    count: Plain
    first: Inline
    state: Plain
    waits: tuple[Wait, ...]


class Parked(Input, frozen=True, kw_only=True):
    """A task the owner put aside: its slug and title, where it opens, since when, why, the
    breaker that stopped its build, and the line that brings it back."""

    slug: Plain
    title: Plain
    href: Href
    since: When
    parked_at: Plain
    why: Inline
    breaker: Inline | None = None
    resume: Plain


class Waits(Input, frozen=True, kw_only=True):
    """The view: the lines of an open, oldest first, the stacks, the most pressing first, and
    the parked tasks."""

    lines: tuple[LineRow, ...] = ()
    stacks: tuple[Stack, ...] = ()
    parked: tuple[Parked, ...] = ()
