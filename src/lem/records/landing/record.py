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
    Standing,
)
from lem.records.landing.review import Filed, JevRead, Reviewed
from lem.records.landing.start import Based, Polished, Rebuilt, Resolution, Started

type Phase = Literal["preparing", "open", "merged", "ended"]
# The owner's three answers to the stop after review rounds that keep leaving a must-fix.
type StopWord = Literal["repair", "merge", "drop"]


class Pull(Frozen, frozen=True, kw_only=True):
    """The pull request: its number, address and title."""

    number: int
    url: str
    title: str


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
    the fix builder can remove them after a restart."""

    round: int
    answer: StopWord
    at: Moment
    tip: Sha | None = None
    contract: str | None = None
    review_seen: Moment | None = None
    kept_paths: tuple[str, ...] = ()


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
    key Lem 0.4.27 reads past; none in a record of that release)."""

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
