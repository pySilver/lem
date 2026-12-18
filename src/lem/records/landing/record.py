"""A task's landing: its round, its phase, and the evidence each step left (`landing.md` A and
B). The due step is derived from this evidence and the world gathered now (`landing.md` C)."""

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
from lem.records.landing.repair import OwnerRepair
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
    """The owner's answer to the stop after review rounds that keep leaving a must-fix
    (`model/landing/review_run.py`): the round it names, numbered across the task's landings,
    his answer, and its moment; for "merge with the findings filed", the tip it pushed with the
    items of the round's must-fix (`tip`) and the criteria's contract mark of that moment
    (`contract`), which the grant of his approval at the proposal compares
    (`model/landing/stop_grant.py`), and his word that he reviews the task as it stood at his
    answer (`review_seen`, the task's `owner_review`), which the grant gives the approval, so
    that a word after his answer holds it. Each is a key Lem 0.4.27 reads past, and none is in
    another answer. A repair keeps the paths of items a refused merge answer filed, so
    the fix builder can remove them after a restart.

    Beside them, a merge answer keeps the key of each reason on the list of its round
    (`listed`, `Landing.stop_lists`), which the grant takes as approved too, and the number of
    the owner's "who merges the task" decisions on record at his answer (`review_count`), which
    the grant gives the approval, so that a word of his after his answer holds it also in the
    same second: keys Lem 0.4.27 reads past too. An answer with no `listed` (a round with no list,
    which only a build of `main` before them recorded) approves the must-fix only, and one with
    no `review_count` is judged by `review_seen`.

    `proof` is the owner's word the answer took, as Lem checked it, which the grant of his
    approval copies into the `Standing` it gives (`stop_grant.granted`): a key the release
    before reads past, and None in an answer kept before Lem kept his words."""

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


class Landing(Frozen, frozen=True, kw_only=True):
    """The landing of one task. `pushed` is the head Lem pushed last, kept before the forge
    call, and `unconfirmed` each head it pushed that no proposal the forge confirmed holds yet,
    oldest first, so that a retry still knows where a rebase began; `taken` is the commit of
    origin's task branch that the branch took in (a teammate's, `Task.own_remote` on `main`);
    `reviews` and `reads` keep every attempt and read of the round; `dispatches` keeps every
    start of the merge agent, of every round, so that a reply counts only from the start it
    answers; `jev` keeps Jev's reads; `archived` keeps the reviews of a landing that started
    over; `rebuilt` adds up each built file Lem rebuilt in the landing's rebases, with the
    latest command for each path; `gap_round` is the task's one gap round, which no new round
    and no start over clears; `seen` is the moment of the owner's Seen of a careful change the
    merge agent merged, which nothing waits on and this release no longer writes (`lem task seen`
    of Lem 0.4.16 writes it, so the key stays for that release's records; the release after this
    one may drop it); `setup_due` is the commit
    whose `checks.setup` the worktree has, kept from before a move of `base` that brings commits
    of the base in (for a feature, also from before its sync or a part's merge moves its
    worktree) until a setup after it passes: while it is set, `base` is due and runs
    the setup (Lem 0.4.5 ran it only when the base changed a dependency file since); `unclean`
    is the board server's cleanup that refused, the owner's or the session's to finish;
    `answers` keeps the owner's answers to the stop after review rounds that keep leaving a
    must-fix, each against the round it names, which no new round and no start over clears (a
    key Lem 0.4.27 reads past; none in a record of that release); `stop_lists` keeps the list
    of reasons the pull request was not green at each stop, one for each stopped round, which
    nothing clears either (a key Lem 0.4.27 reads past too); `base_broken` keeps each
    criterion's test that Lem named as broken by the base and not by the polish pass, whose
    files the repair builder may change, and which the pull request lists; no new round and no
    start over clears it, since the branch still holds each repair (a key Lem 0.4.30 reads
    past; none in a record of that release); `first_approval` is the moment of the owner's
    first approval that the proposal after a conflict's resolution ended
    (`merge_approval.first_of`), by which his next approval ranks in the merge line
    (`front_authority.of`), so that the task comes back before each task approved after it; a
    start over clears it (a key the release before reads past; none in a record it wrote, whose
    next approval ranks by its own moment); `repairs` keeps each repair of the owner's at the
    merge call, oldest first, which no new round and no start over clears
    (`model/landing/owner_repair.py`; a key Lem 0.4.33 reads past, and none in a record it
    wrote); `review_limited` is the moment of the session's first word that the task limits the
    review (`lem land read SLUG --limited`), by which each later read of the task, a bare one
    too, gives a valid early review to a reviewer and records none itself
    (`app/landing/review.py:limits`); nothing clears it (a key Lem 0.4.34 reads past, and none
    in a record it wrote)."""

    round: int = 1
    relands: int = 0
    phase: Phase = "preparing"
    pull: Pull | None = None
    pushed: Sha | None = None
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
