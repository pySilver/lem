"""The workspaces of the machines, as the switcher at the foot of the sidebar and the page at
`/` show them: each with what waits and what runs there, or the line of its machine when that
machine does not answer."""

from lem.board.inputs.parts import Chip, Input, When
from lem.board.inputs.text import Href, Plain


class Answer(Input, frozen=True, kw_only=True):
    """When a joined computer last answered for a workspace: the moment, which the browser's
    clock moves on (`last answer 2m 05s ago`), the milliseconds after it from which the row says
    that it is from that answer, and whether it says so at the page's render; the browser's
    clock shows the sign from then on, with no push."""

    when: When
    old_after: int
    old: bool = False


class Silent(Input, frozen=True, kw_only=True):
    """The line of a joined machine that does not answer, made from its name and its last
    answer only, never from what the look's HTTP library said: its words (`studio does not
    answer`, `studio has not answered yet`) and, when it answered once, the
    moment of that answer, which the browser's clock moves on (`last answer 34h 00m ago`)."""

    words: Plain
    last: When | None = None


class Space(Input, frozen=True, kw_only=True):
    """A workspace of a machine: its id, its name (`studio/shop` with two machines; none for
    the one item of a machine that has not answered yet), its path, what it says (`2 wait for
    you · 3 building · 1 queued · 1 in checks and review`), the line of its machine when that
    machine does not answer, which it says in place of the counts, its hover, the address of
    its board, whether it is this board, whether something waits there, whether its machine
    answers, and, for another machine's workspace that answers, when that machine last
    answered."""

    id: Plain
    name: Plain
    host: Plain | None = None
    path: Plain | None = None
    says: Plain
    silent: Silent | None = None
    title: Plain | None = None
    href: Href | None = None
    here: bool = False
    waits: bool = False
    reachable: bool = True
    answer: Answer | None = None


class Group(Input, frozen=True, kw_only=True):
    """The workspaces of one machine, under its name (`Workspaces` with one machine)."""

    id: Plain | None = None
    head: Plain
    spaces: tuple[Space, ...]


class Switcher(Input, frozen=True, kw_only=True):
    """The switcher: this workspace's name and machine, its hover, how many other workspaces
    have something that waits and that count's hover, the groups of its menu (none with one
    workspace), the menu's words, and the words of the link to every workspace."""

    name: Plain
    host: Plain | None = None
    title: Plain
    waiting: int = 0
    waiting_title: Plain | None = None
    groups: tuple[Group, ...] = ()
    menu: Plain | None = None
    every: Plain | None = None


class Box(Input, frozen=True, kw_only=True):
    """A workspace on the page of every workspace: its id, its name, its path, its board's
    address (none when its machine does not answer), whether something waits there, its chips
    (one, with what its row of the switcher says: `2 wait for you · 3 building · 1 queued · 1
    in checks and review`; none when its machine does not answer, whose line stands over its
    rows), and, for another machine's workspace that answers, when that machine last
    answered."""

    id: Plain
    name: Plain
    path: Plain
    href: Href | None = None
    waits: bool = False
    title: Plain | None = None
    chips: tuple[Chip, ...] = ()
    answer: Answer | None = None


class Machine(Input, frozen=True, kw_only=True):
    """One machine on the page of every workspace: its name (only when the page lists two or
    more), the line of a machine that does not answer, and its workspaces, the last it gave for
    a machine that does not answer, and none for one that never answered or gave none."""

    host: Plain | None = None
    silent: Silent | None = None
    boxes: tuple[Box, ...] = ()


class Workspaces(Input, frozen=True, kw_only=True):
    """The page at `/`: the machine, the line of how many repositories use Lem and where, and
    each machine with its workspaces, the waiting first and the machines that do not answer
    last, or none yet."""

    host: Plain
    ask: Plain
    machines: tuple[Machine, ...] = ()


class Failure(Input, frozen=True, kw_only=True):
    """A page that failed or a machine that does not answer: its title, what happened, and
    the fix, when there is one."""

    title: Plain
    said: Plain
    fix: Plain | None = None
