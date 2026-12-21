"""What the list of what waits for the owner reads of each task, and its rows (`board_model.Model`
and `waits_of` on `main`).

A task's record says most of it; the rest is a look at the world that `app/owner` gathers once:
the task's newest session as the terminal shows it, the guard's stop that stands, whether its
worktree is there, and whether the forge calls its pull request conflicting. A row is one thing
the owner does, with its kind, its key, its task and the moment it began to wait.
"""

from typing import Literal

from lem.records.base import Frozen, Moment, Sha, Slug
from lem.records.record import Record

type Kind = Literal[
    "breaker",
    "session",
    "stopped",
    "criteria",
    "held",
    "after_dropped",
    "blocked",
    "choice",
    "plan",
    "review",
    "merge",
]


class Session(Frozen, frozen=True, kw_only=True):
    """The newest session and its signs of work. Keep the 429 and next try while it waits for the
    plan limit, and `wake_unread_in` while the wake line waits in its mailbox, so the board can
    tell a wait from a missed wake.
    """

    live: bool
    since: Moment
    # Whether Lem no longer counts the session as the task's carrier (`agents.live`, inverted).
    # A session the terminal lists but does not draw is neither live nor gone; one outside the
    # command's window that no read of the windows tells is None. Made at each look.
    gone: bool | None = False
    unanswered: bool = False
    working: bool = False
    signs: bool = False
    sign: Moment | None = None
    shell: bool = False
    ended: Moment | None = None
    waits: Moment | None = None
    next_try: Moment | None = None
    wake_unread_in: str | None = None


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
    """One task as the list reads it: its record and the look at the world."""

    record: Record
    session: Session | None = None
    stop: Stop | None = None
    worktree: bool = False
    conflict: bool = False
    # Whether the board's server gave a queued task its turn (`need.turned`).
    turned: bool = False
    basis: MergeBasis = MergeBasis()
    read_after_refusal: bool | None = None


class Row(Frozen, frozen=True, kw_only=True):
    """One wait by its shared key and the moment it began. Keep the newest question distinct from
    that start. A stalled row can name its due step and a merge row can say why approval no
    longer stands.
    """

    kind: Kind
    key: str
    task: Slug
    since: Moment
    deaf: bool = False
    unread: bool = False
    restarted: bool = True
    after: tuple[Slug, ...] = ()
    say: str | None = None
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
