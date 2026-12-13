"""The pull request's proposal, each start of the merge agent and its read, and the owner's
standing merge (`landing.md` A, `Proposed`, `MergeRead`, `Standing`), with the key of each reason
a proposal is not green (`ReasonKey`)."""

from typing import Literal

from lem.records.base import Frozen, Moment, Sha, TaskPath
from lem.records.owner_word import OwnerWord


class OwnerMerge(Frozen, frozen=True, kw_only=True):
    """The owner's merge refused for the base: it stands while coverage holds and the reasons
    are the same, else it ended; why, either way."""

    state: Literal["stands", "ended"]
    why: str


class ReasonKey(Frozen, frozen=True, kw_only=True):
    """One reason a proposal is not green by what it is, not by its words: its kind, the fixed
    word of the rule that gave it (`model/landing/green_reason.py`), and its subject where the
    kind can give more than one (a path, a criterion's number, a decision's id, the review that
    left a must-fix). A reworded reason keeps its key. `facts` is the digest of the facts its
    words hold beside their template (a count, a command, a silent source, what a lowered bar is),
    so that a changed fact is another key and a changed template is not (a key that the release
    before reads past; None in a key of the first form, which Lem 0.4.10 to 0.4.12 write, and
    which the rule of the owner's approval does not compare). `unproven` is of the first form
    only: Lem 0.4.10 to 0.4.12 write it true for a must-fix and for two lowered bars in one
    file, no reader takes it, and no record of Lem 0.4.13 or later holds it; Lem 0.4.14, which
    reads no record of 0.4.12, may drop it."""

    kind: str
    subject: str | None = None
    unproven: bool = False
    facts: str | None = None


class Proposed(Frozen, frozen=True, kw_only=True):
    """`propose`: the tip and the base its checks ran on, the criteria's contract mark it
    proposed under, green or the reasons it is not, the careful call and whether it includes
    the owner's word, the notes, the pull request's text the forge confirmed and the body that
    waits, the details the merge agent reads beside that text (`details`: the whole text of the
    proposal, which only the proposal writes and an edit of the body leaves as it is; a key
    that the release before reads past, and None in a proposal that a release before the
    details made, whose `text` is the whole text), whether a merge read carried, the owner's
    standing merge, who acts on the merge, and the `branch.one_lab` it took (`one_lab`; a
    proposal of Lem 0.4.8 or before has none, and reads as `owner`, the rule of those
    releases), and the key of each
    cause it is not green (`reason_keys`; None in a proposal of Lem 0.4.9 or before), which are
    not one for each reason: a cause that another reason's words say has a key of its own. The
    rule of the owner's approval reads the keys (`merge_approval.stands`)."""

    tip: Sha
    base: Sha
    contract: str | None = None
    green: bool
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


class MergeRead(Frozen, frozen=True, kw_only=True):
    """The merge agent's read of a tip on a base: its verdict, its call on a moved base, why,
    the read it carried from, the attempts, an unusable answer, the brief it read, the
    dispatch it answers, the gap a builder can close that a call names (`gap`, a key that
    Lem 0.4.3 reads past, so that it reads the read as the call it is), and the read's own
    review file (`review`, a key that Lem 0.4.3 reads past too), which the list of what merged
    shows for the read a merge followed. `owner_careful` says that the owner's careful word was
    on the task when the read was made, a key that Lem 0.4.16 reads past; a read with none reads
    as made before the word (`mergeread.latest`).

    `why` of a read with a `base_call` is the sentence of that call on the moved base, which the
    merge commit's line and the line of the covered base give; of any other read, the reason for
    its verdict. `verdict_why` is the merge agent's reason for its verdict on a moved base, the
    text after the verdict on its line, and on a carried read the same text as its `why`: a key
    that Lem 0.4.25 reads past, and None in a read of Lem 0.4.25 or before. Read both through
    `merge_why.verdict_why` and `merge_why.base_why`, which tell the two forms apart; only the
    two readers of the base sentence, `merge_call.moved_line` and
    `reconcile_coverage.on_other_tree`, read `why` themselves, after their own check of a safe
    `base_call`, as Lem 0.4.25 does.

    `criteria_digest` is the digest of the task's criteria with their tests when the read was
    recorded (`green_proof.criteria_digest`), which a carry of the read keeps: the server's run
    of the front of the merge line is the server's only while it is the digest of now
    (`front_round.py`). A key the release before reads past, and None in a read it wrote, whose
    authority gives the run to the task's session."""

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
    at: Moment


class GapRound(Frozen, frozen=True, kw_only=True):
    """The task's one gap round, written before its builder starts: the tip of the read that
    named the gap, the gap's sentence, and the moment, after which the reviews count their
    rounds again."""

    tip: Sha
    gap: str
    at: Moment


class Standing(Frozen, frozen=True, kw_only=True):
    """The owner's merge, refused for the base, that the server carries out once the task is
    rebased and its checks pass on the new base (`merge_wakes.stands`; a safe read never covers
    it, `merge_recheck.refusal`), or that his answer "merge with the findings filed" at the stop
    after review rounds that keep leaving a must-fix gives the proposal of the change he
    answered (`model/landing/stop_grant.py`, act `stop-answer`): the tip, the digest of the
    reasons it was not green, his act,
    and the keys of the reasons he saw (`reason_keys`; None where the proposal he saw had none).
    The rule of his approval compares the keys (`merge_approval.stands`); the digest judges an
    approval whose keys are none or of the first form (`merge_texts.holds`). `review_seen` is
    his word that he reviews the task (`Task.owner_review`) as the approval saw it when he gave
    it: None where he had said none, or where a Lem before 0.4.15 wrote it. `review_count` is the
    number of his "who merges the task" decisions on record that his stop answer saw
    (`StopAnswer.review_count`), so that a word of his after it holds the approval also in the
    same second (`merge_approval_keys.heard`): a key Lem 0.4.27 reads past, and None in an
    approval of any other act, which `review_seen` judges. `proof` is the owner's word that
    granted it, as Lem checked it (`merge_approval.granted`), which the server's merge of it
    carries into its intent: a key the release before reads past, and None in an approval
    granted before Lem kept his words. `criteria_digest` is the digest of the task's criteria
    with their tests when he gave it (`green_proof.criteria_digest`), which each carry to a new
    tip keeps: the server's run of the front of the merge line is the server's only while it is
    the digest of now (`front_round.py`). A key the release before reads past, and None in an
    approval it wrote, whose authority gives the run to the task's session."""

    tip: Sha
    reasons_digest: str
    by_act: str
    at: Moment
    reason_keys: tuple[ReasonKey, ...] | None = None
    review_seen: Moment | None = None
    review_count: int | None = None
    proof: OwnerWord | None = None
    criteria_digest: str | None = None
