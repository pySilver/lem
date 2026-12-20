"""A task's landing: its round, its phase, and the evidence each step left. The due step is
derived from this evidence and the world gathered now."""

from typing import Literal

from lem.records.base import Frozen, Moment, Sha
from lem.records.landing.checks import Checked
from lem.records.landing.merge import (
    Cleaned,
    MergeAccepted,
    Merged,
    MergeIntent,
    Refused,
    Unclean,
)
from lem.records.landing.propose import (
    GapRound,
    MergeDispatch,
    MergeRead,
    Proposed,
    ReasonKey,
    Standing,
)
from lem.records.landing.repair import OwnerRepair, RepairEnded
from lem.records.landing.review import Filed, JevRead, Reviewed
from lem.records.landing.start import (
    BaseBroken,
    Based,
    Polished,
    Rebuilt,
    Resolution,
    Started,
)
from lem.records.owner_word import OwnerWord

type Phase = Literal["preparing", "open", "merged", "ended"]
# The owner's three answers to the stop after review rounds that keep leaving a must-fix.
type StopWord = Literal["repair", "merge", "drop"]


class Pull(Frozen, frozen=True, kw_only=True):
    """The pull request: its number, address and title."""

    number: int
    url: str
    title: str


class Listed(Frozen, frozen=True, kw_only=True):
    """One reason the pull request was not green at the stop, as `green.found` gave it: its key,
    and the owner's words for it (none where another reason's words say it)."""

    key: ReasonKey
    text: str | None = None


class StopList(Frozen, frozen=True, kw_only=True):
    """The list of every reason the pull request was not green when the review's round `round`
    stopped the task, in the order the owner reads them, written once in the write of that
    round (`model/landing/stop_list.py`): what the stop's question shows him, and what his
    answer "merge with the findings filed" approves."""

    round: int
    reasons: tuple[Listed, ...]
    at: Moment


class StopAnswer(Frozen, frozen=True, kw_only=True):
    """His answer by round across landings. `stop_grant.granted` checks the pushed tip and contract
    and carries his proof and review count. Without `listed` he approved only the must-fix. Keep
    filed paths on repair so the builder can remove the items even after a restart. A repair
    keeps his note (`note`) and its fix builder's end with no commit (`ended`).
    """

    round: int
    answer: StopWord
    at: Moment
    tip: Sha | None = None
    contract: str | None = None
    review_seen: Moment | None = None
    kept_paths: tuple[str, ...] = ()
    listed: tuple[ReasonKey, ...] | None = None
    review_count: int | None = None
    proof: OwnerWord | None = None
    note: str | None = None
    ended: RepairEnded | None = None


class ScopeEnd(Frozen, frozen=True, kw_only=True):
    """The end of review round `round` (numbered across the task) by its fix builder, which
    made no edit: the fix of one of its must-fix would change an approved criterion, bring a
    new risk that needs the owner's consent, or take a step that cannot be undone (`why`)."""

    round: int
    why: str
    at: Moment


class Draft(Frozen, frozen=True, kw_only=True):
    """The fast review's pull request and the criteria its brief covered."""

    number: int
    url: str
    tip: Sha
    base: Sha
    criteria_digest: str | None = None
    review: str | None = None
    evidence: str | None = None


class Landing(Frozen, frozen=True, kw_only=True):
    """Keep unconfirmed heads so a retry knows where the rebase began. Match replies to dispatches
    across rounds. A start over clears `first_approval`, the place kept through conflict repair,
    but keeps the gap round, stop answers and lists, base fixes, owner repairs and review limit.
    `setup_due` stays until setup passes.
    """

    round: int = 1
    relands: int = 0
    phase: Phase = "preparing"
    pull: Pull | None = None
    pushed: Sha | None = None
    draft: Draft | None = None
    unconfirmed: tuple[Sha, ...] = ()
    taken: Sha | None = None
    started: Started | None = None
    based: Based | None = None
    polished: Polished | None = None
    checked: Checked | None = None
    reviews: tuple[Reviewed, ...] = ()
    filed: tuple[Filed, ...] = ()
    resolution: Resolution | None = None
    proposed: Proposed | None = None
    reads: tuple[MergeRead, ...] = ()
    dispatches: tuple[MergeDispatch, ...] = ()
    standing: Standing | None = None
    refused: Refused | None = None
    intent: MergeIntent | None = None
    accepted: MergeAccepted | None = None
    merged: Merged | None = None
    cleaned: Cleaned | None = None
    jev: tuple[JevRead, ...] = ()
    archived: tuple[Reviewed, ...] = ()
    rebuilt: tuple[Rebuilt, ...] = ()
    gap_round: GapRound | None = None
    seen: Moment | None = None
    setup_due: Sha | None = None
    unclean: Unclean | None = None
    answers: tuple[StopAnswer, ...] = ()
    stop_lists: tuple[StopList, ...] = ()
    base_broken: tuple[BaseBroken, ...] = ()
    first_approval: Moment | None = None
    repairs: tuple[OwnerRepair, ...] = ()
    review_limited: Moment | None = None
    scope_ends: tuple[ScopeEnd, ...] = ()
