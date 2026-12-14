"""What every stage of the landing reads: the world gathered now, and what a stage says of it,
held or due (`landing.md` C).

The world is gathered fresh by `app/landing/world.py` before each step: the worktree, origin's
base and the task's branch there, the forge's pull request, the settings of the main checkout and
the moment; the cleanup of a task that ended reads less, from git alone
(`app/landing/cleanup_world.py`). A stage's `holds` reads it with the record and says `Held` or
`Due`; nothing here starts a process or reads a clock. git's merge of the tip the owner approved
onto origin's base, which carries his approval over a clean rebase, is no fact of the world:
`propose` alone reads it, and asks git for it itself (`app/landing/propose_onto.py`).
"""

from collections.abc import Callable
from typing import TYPE_CHECKING, Literal

import msgspec

from lem.model.decisions.experts import OneLab
from lem.model.landing.feature_seen import Feature
from lem.model.landing.queue_evidence import Event
from lem.records.base import Frozen, Moment, Sha, Slug

if TYPE_CHECKING:
    from lem.records.record import Record

type Verb = Literal[
    "start",
    "base",
    "polish",
    "checks",
    "read",
    "file",
    "explainer",
    "propose",
    "merge-review",
    "gap",
    "repair",
    "merge",
    "merged",
    "clean",
    "stop",
]
# No step is due: the task waits (for the owner, a builder, the forge), it ended, or it is not
# ready to land.
type Rest = Literal["wait", "done", "none"]
# A builder job, taken by the session rather than by a command.
type Builder = Literal["review-fix"]
type Merger = Literal["owner", "merger"]
# Who takes a due step (`taker.py`): the board's server, the task's session, or the owner.
type Actor = Literal["server", "session", "owner"]


class Rules(Frozen, frozen=True, kw_only=True):
    """The settings a landing reads, from the main checkout: the base, who lands (`land`, as the
    team's, the local and the developer's home file join, and `own_land` where only the
    developer's own files make it the owner), whether experts of one lab settle a decision,
    what lands, the protected branches, the checks, and each built file with the command that
    writes it."""

    base: str
    land: Literal["agent", "owner"] = "agent"
    own_land: bool = False
    one_lab: OneLab = "agent"
    history: Literal["squash", "keep"] = "squash"
    protected: tuple[str, ...] = ()
    commands: tuple[str, ...] = ()
    serial: tuple[str, ...] = ()
    setup: tuple[str, ...] = ()
    own_checks: bool = False
    built: dict[str, str] = msgspec.field(default_factory=dict)


class PullSeen(Frozen, frozen=True, kw_only=True):
    """The task's pull request as the forge reports it now; `behind` when a rule of the base
    branch wants its head up to date with the base, and it is not (GitHub's `BEHIND`), which
    the forge says again at each look; `labels`, the names of its labels as they stand."""

    number: int
    url: str
    title: str
    body: str = ""
    author: str | None = None
    state: Literal["open", "closed", "merged"]
    head: Sha
    base: str
    queued: str | None = None
    dequeued: str | None = None
    queue_event: Event | None = None
    queue_entered: Event | None = None
    merge_commit: Sha | None = None
    merged_head: Sha | None = None
    base_parent: Sha | None = None
    behind: bool = False
    labels: tuple[str, ...] = ()


class World(Frozen, frozen=True, kw_only=True):
    """The facts of one moment: the task's branch and worktree (its tip and tree, clean, a
    rebase or a merge in progress), origin's base, its tree and whether the tip holds it, and
    for a tip that does not hold it whether git's merge of the tip onto it has a conflict
    (`base_conflict`), origin's task branch and whether the tip holds it, the local branch and
    whether origin's base holds it, the pull request on record, the open ones on the branch
    while none is on record (`candidates`), the settings and the moment; the checked tip and
    the commits after it that only add the items `file` named (`item_chain`); the newest
    answered review's tip when git proves that the tip proposed before is that tip with only
    the items Lem filed after it (`proposal_items_from`); the newest answered review's tip when
    git proves that one commit after it, up to the checked tip of `item_chain` or the tip, only
    trims the tests that review named out of reach (`trimmed_from`, `trim_carry.py`); for an
    open pull request, the task that holds the front of the merge line (`front`,
    `merge_front.py`, None when none does or the phase is another); and for a feature, its
    parts and the open pull requests into its branch (None for a task that no part names); and
    the landing's round in which the explainer page of the tip and its picture were made, None
    when they are not (`explained`, `explainer_row.py`)."""

    rules: Rules
    branch: str
    base: Sha
    base_tree: Sha
    now: Moment
    tip: Sha | None = None
    tree: Sha | None = None
    clean: bool = False
    rebasing: bool = False
    merging: bool = False
    base_in_tip: bool = False
    base_conflict: bool = False
    remote: Sha | None = None
    remote_in_tip: bool = False
    local: Sha | None = None
    local_in_base: bool = False
    pull: PullSeen | None = None
    candidates: tuple[PullSeen, ...] = ()
    item_chain: tuple[Sha, ...] = ()
    proposal_items_from: Sha | None = None
    own_item_removed_from: Sha | None = None
    trimmed_from: Sha | None = None
    repair_same: bool = False
    dequeued: str | None = None
    front: Slug | None = None
    feature: Feature | None = None
    explained: int | None = None
    # The newest answered review's tip, or the tip of the landing's newest rebase, when git
    # proves that the tip now is that tip with only the items Lem filed in this landing after it
    # (`item_carry.filed`); `review_cover.covers` judges which of the two the review covers.
    filed_items_from: Sha | None = None

    def items_from(self, tip: Sha) -> bool:
        """Whether the item-only history joins the checked tip to this tip."""
        chain = self.item_chain
        if not chain or chain[0] != tip:
            return False
        return chain[-1] == self.tip


class Held(Frozen, frozen=True, kw_only=True):
    """A stage whose evidence holds for the world now, and why."""

    why: str


class Due(Frozen, frozen=True, kw_only=True):
    """The step that is due and why; `by` says who merges when the merge is due, `standing`
    that it is the owner's merge that stands, which the board's server carries out, and `actor`
    who takes the step, once `taker.taken` read it (none for a rest or a parked task)."""

    step: Verb | Rest | Builder
    why: str
    by: Merger | None = None
    standing: bool = False
    actor: Actor | None = None


# A row of a phase: what a stage says of the record and the world now (`phases.PREPARING`).
type Rule = Callable[[Record, World], Held | Due]
