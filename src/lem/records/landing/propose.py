"""The pull request's proposal, each start of the merge agent and its read with what a call
offers the owner, and the owner's standing merge (`Proposed`, `MergeRead`, `MergeOffer`,
`Standing`), with the key of each reason a proposal is not green (`ReasonKey`)."""

from typing import Literal

from lem.records.base import Frozen, Moment, Sha, TaskPath
from lem.records.owner_word import OwnerWord


class OwnerMerge(Frozen, frozen=True, kw_only=True):
    """The owner's merge refused for the base: it stands while coverage holds and the reasons
    are the same, else it ended; why, either way."""

    state: Literal["stands", "ended"]
    why: str


class ReasonKey(Frozen, frozen=True, kw_only=True):
    """A cause by its kind, rule and subject (`model/landing/green_reason.py`). `facts` digests
    what the words report so a changed fact gives another key and a changed template does not.
    The owner's approval skips comparison of the first form, which lacks `facts`.
    """

    kind: str
    subject: str | None = None
    unproven: bool = False
    facts: str | None = None


class Proposed(Frozen, frozen=True, kw_only=True):
    """What the proposal covered and who merges it. `details` keeps the whole proposal through
    edits of the forge's body. Older records keep it in `text`. `merge_approval.stands` compares
    one key per cause, since the words of one reason can name another.
    """

    tip: Sha
    base: Sha
    contract: str | None = None
    green: bool
    link_case: bool = False
    reasons: tuple[str, ...] = ()
    careful: bool = False
    owner_careful: bool = False
    notes_path: TaskPath | None = None
    text: TaskPath | None = None
    text_waits: TaskPath | None = None
    details: TaskPath | None = None
    merge_review: Literal["carried"] | None = None
    merge_review_why: str | None = None
    owner_merge: OwnerMerge | None = None
    who_acts: Literal["owner", "merger"]
    at: Moment
    one_lab: Literal["agent", "owner"] | None = None
    reason_keys: tuple[ReasonKey, ...] | None = None


class MergeDispatch(Frozen, frozen=True, kw_only=True):
    """One start of the merge agent: its number, which its reply carries back, the tip, base
    and round of its brief, the seat it was started on, and the brief it reads."""

    number: int
    tip: Sha
    base: Sha
    round: int
    seat: str
    brief: TaskPath
    at: Moment


class MergeOffer(Frozen, frozen=True, kw_only=True):
    """What the merge agent offers the owner with a call: what failed, the risk, the fix a
    builder can make and what only he can check, each for every must-fix of the call on one
    line, and `Repair` with its reason when it recommends the fix
    (`model/landing/merge_offer.py`)."""

    failure: str | None = None
    risk: str | None = None
    fix: str | None = None
    check: str | None = None
    recommended: Literal["Repair"] | None = None
    why: str | None = None


class MergeRead(Frozen, frozen=True, kw_only=True):
    """The merge agent's verdict on a tip and base. With `base_call`, `why` explains the moved
    base. Read the verdict through `merge_why.verdict_why` to take either record form. Carry
    `criteria_digest` and `offer` with the read. Without a current match the task's session
    takes the front run.
    """

    tip: Sha
    base: Sha
    base_tree: Sha
    verdict: Literal["merge", "call"] | None = None
    base_call: Literal["safe", "another round"] | None = None
    why: str | None = None
    verdict_why: str | None = None
    carried_from: Sha | None = None
    attempts: int = 1
    no_answer: bool = False
    by: str | None = None
    brief: TaskPath | None = None
    dispatch: int | None = None
    gap: str | None = None
    review: TaskPath | None = None
    owner_careful: bool = False
    criteria_digest: str | None = None
    offer: MergeOffer | None = None
    at: Moment


class GapRound(Frozen, frozen=True, kw_only=True):
    """The task's one gap round, written before its builder starts: the tip of the read that
    named the gap, the gap's sentence, and the moment, after which the reviews count their
    rounds again."""

    tip: Sha
    gap: str
    at: Moment


class Standing(Frozen, frozen=True, kw_only=True):
    """The owner's merge held for the base or granted at the review stop. Compare the causes he saw
    (`merge_approval.stands`), by digest for old keys. `review_count` catches a later word even
    in the same second. Carry his `proof` into the intent. The server needs a current
    `criteria_digest` to take the front.
    """

    tip: Sha
    reasons_digest: str
    by_act: str
    at: Moment
    reason_keys: tuple[ReasonKey, ...] | None = None
    review_seen: Moment | None = None
    review_count: int | None = None
    proof: OwnerWord | None = None
    criteria_digest: str | None = None
