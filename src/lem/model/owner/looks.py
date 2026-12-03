"""What the list of what waits for the owner reads of each task, and its rows (`board_model.Model`
and `waits_of` on `main`).

A task's record says most of it; the rest is a look at the world that `app/owner` gathers once:
the task's newest session as the terminal shows it, the guard's stop that stands, whether its
worktree is there, whether the forge calls its pull request conflicting, and the owner's rule
of a pick by time. A row is one thing the owner does, with its kind, its key, its task and the
moment it began to wait.
"""

from typing import Literal

from lem.model.owner.pick import Rule
from lem.records.base import Frozen, Moment, Sha, Slug
from lem.records.record import Record

type Kind = Literal[
    "breaker",
    "session",
    "stopped",
    "criteria",
    "held",
    "card",
    "after_dropped",
    "blocked",
    "plan",
    "review",
    "merge",
]


class Session(Frozen, frozen=True, kw_only=True):
    """The task's newest session: whether its pane has its agent, when it opened, whether
    it left the newest wake-up unanswered, whether its newest turn runs, and its signs of work
    as `lem session list` reads them (whether they read, its newest sign, a shell command that
    runs, and the moment its newest turn ended, None while it runs or when not known).

    The terminal names its id. The saved cards name the questions that belong to it.
    """

    live: bool
    since: Moment
    unanswered: bool = False
    working: bool = False
    id: str | None = None
    cards: frozenset[str] = frozenset()
    signs: bool = False
    sign: Moment | None = None
    shell: bool = False
    ended: Moment | None = None


class Stop(Frozen, frozen=True, kw_only=True):
    """The guard's stop that stands over a task whose session lives: when, whether Lem could
    not read the session, and whether a fresh session took the stopped one's place first."""

    at: Moment
    unread: bool = False
    restarted: bool = True


class MergeBasis(Frozen, frozen=True, kw_only=True):
    """The workspace's last fetched base commit and tree, its landing settings (who lands, and
    whether only the developer's own files make him the owner), whether a part names the task
    (a feature, which the owner merges), and the task that holds the front of the merge line
    (`model/landing/merge_front.py`)."""

    tree: Sha | None = None
    land: Literal["agent", "owner"] | None = None
    own_land: bool = False
    base: Sha | None = None
    feature: bool = False
    front: Slug | None = None


class Look(Frozen, frozen=True, kw_only=True):
    """One task as the list reads it: its record, the look at the world, and the owner's rule
    of a pick by time."""

    record: Record
    session: Session | None = None
    stop: Stop | None = None
    worktree: bool = False
    conflict: bool = False
    basis: MergeBasis = MergeBasis()
    read_after_refusal: bool | None = None
    pick: Rule = Rule()


class Row(Frozen, frozen=True, kw_only=True):
    """One thing that waits for the owner: its kind, its key (the board's, the pushes' and the
    Inbox's), its task, and since when (the moment its wait began, which the Inbox takes); the
    moment the newest question of its wait reached him, `asked`, when it is later (`waited`);
    then the facts of its kind (a card's `meanwhile` is the
    line of what waits for its answer, and its `takes` the line of the rule of a pick by time,
    `pick.line`; a stop's `stalled` that no stop was logged, but a due step of the session's did
    not start, with that step, `step`, when the record names it; a merge's `approval` why the
    owner's approval on record does not stand now, by the one rule)."""

    kind: Kind
    key: str
    task: Slug
    since: Moment
    deaf: bool = False
    unread: bool = False
    restarted: bool = True
    after: tuple[Slug, ...] = ()
    say: str | None = None
    card: str | None = None
    prompt: str | None = None
    meanwhile: str | None = None
    takes: str | None = None
    why: str | None = None
    tip: Sha | None = None
    conflict: bool = False
    base_tree: Sha | None = None
    read_after_refusal: bool | None = None
    stalled: bool = False
    step: str | None = None
    approval: str | None = None
    asked: Moment | None = None


def waited(row: Row) -> Moment:
    """The moment `row` has waited for the owner since, as the list shows and orders it: when
    the newest question of its wait reached him, else when its wait began."""
    return row.since if row.asked is None else row.asked


type Rows = tuple[Row, ...]
type Looks = tuple[Look, ...]
