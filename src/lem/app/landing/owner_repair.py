"""`lem land repair`: the owner's repair at the merge call, the act in his name
(`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, task 2;
`model/landing/owner_repair.py` holds its rules).

`lem land repair SLUG --tip TIP --typed SENTENCE|--reply ID` takes his answer Repair to the merge
call on the proposed tip TIP, with the proof of his word, read under the step lock on the record
read again: his reply that picks Repair on the merge question of TIP, or a sentence he typed after
Lem put that merge to him. Its moment is the newest of the proposal or a later refusal or merge
call (`owner_proof.merge_since`), the merge agent's newest settled read of TIP, and the end of his
newest repair of TIP, so that a word from before the call, or the word a repair already took,
proves nothing: one word starts one builder. What to repair is his own words, which the proof
gives (`word.heard_words`), never an option of the command: the note on his Repair, or the whole
message that holds his typed sentence.

It is taken beside the due step (`merge_step.Hooks.admits`) while his merge of TIP is his: the due
step is his merge, or the wait behind the front of the merge line; and while his repair of TIP
waits for his words, when his answer to the question of what to repair (`--reply` on that
question, `asked_for.repair_put`) or a sentence he typed gives them. A hold of a step or a release
comes first, and is no such step, so the repair waits for it (decision 11 of the task).

The write of his repair with his words starts the span of its builder in the same write, and names
next one builder with the job "the owner's repair at the merge" and the merge agent's review. A
Repair with no words of his starts no builder: the question of what to repair waits in his Inbox
thread. When the builder replies with a commit, the tip moved, and `lem land next` names the new
round, which the session starts before it ends the span. With no commit, `lem land repair SLUG
--none "REASON"` ends the repair with the builder's reason and the span in one write
(`owner_repair_end.py`): the hold of the tip ends, and its merge is his again.
"""

from functools import partial
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.landing import merge_step, owner_proof
from lem.app.landing.mergeread import REVIEW
from lem.app.owner import word
from lem.kernel.envelope import Envelope, Next
from lem.kernel.errors import Refusal
from lem.model.landing import counted_read, merge, mergeread
from lem.model.landing import owner_repair as rules
from lem.records.base import Frozen
from lem.records.landing.record import Landing
from lem.records.landing.repair import OwnerRepair

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.model.landing.world import Due, Verb
    from lem.records.base import Moment
    from lem.records.record import Record

# The check of the proof a call carries, with his own words beside his word
# (`cli/owner_word.py`, `hear_words`).
type HearWords = Callable[[word.Act], word.Heard]

STEP: Verb = "repair"
# The standing text of the builder's job, by its place in the plugin.
JOB = 'prompts/landing-gap.md, "The owner\'s repair at the merge"'
# The option of the merge question that his repair carries out.
PICK = "Repair"


class Proofs(msgspec.Struct, frozen=True, kw_only=True):
    """The check of the proof of his word the call carries: against the merge question of the
    tip (`merge`, his Repair), and against the question of what to repair (`what`, his answer
    there), each with his own words beside his word."""

    merge: HearWords
    what: HearWords


class Repaired(Frozen, frozen=True, kw_only=True):
    """His repair as it is on record after the call, and the merge agent's review of the read
    that counts now, by its whole path; None with no such read."""

    repair: OwnerRepair
    review: str | None = None


def since(landing: Landing, asked: Moment) -> Moment:
    """The moment Lem put his merge of the proposed tip to him, no earlier than `asked`, the
    proposal's: the newest of the proposal or a later refusal or merge call, the merge agent's
    newest settled read of the tip, and the end of his newest repair of the tip with no
    commit; and no earlier than the word that repair took (`taken`)."""
    read = mergeread.latest(landing)
    gone = rules.ended(landing)
    moments = (
        owner_proof.merge_since(landing),
        None if read is None else read.at,
        None if gone is None or gone.ended is None else gone.ended.at,
        None if gone is None else taken(gone),
    )
    return max((asked, *(moment for moment in moments if moment is not None)))


def taken(found: OwnerRepair) -> Moment:
    """The moment after which a word of his proves a new act on the repair `found`: its own
    moment, and no earlier than the word it took, so that one word starts one builder."""
    return max(found.at, found.proof.at)


def act_of(slug: str, tip: str, moment: Moment, *, pick: str | None) -> word.Act:
    """The act in his name: his repair of the task `slug` at `tip`, put to him at `moment`,
    which his answer that picks `pick` carries out (None: any answer of his)."""
    return word.Act(
        task=slug,
        kind="repair",
        since=moment,
        what=f"the owner's repair of {slug} at {tip}",
        pick=pick,
    )


def review_of(context: Context) -> str | None:
    """The merge agent's review of the read that counts on origin's base as it is now, by its
    whole path; None with no such read."""
    read = counted_read.counted(context.record, context.world)
    if read is None:
        return None
    return str(context.folder / (read.review or REVIEW))


def his_merge(context: Context, due: Due) -> bool:
    """Whether his repair is taken beside the due step `due`: while his repair of the
    proposed tip waits for his words, `due` is its wait; with no repair of it that runs, his
    merge of the proposed tip is his (`merge.lined`), and `due` is that merge or the wait
    behind the front of the merge line (decision 11 of the task)."""
    record, world = context.record, context.world
    found = rules.running(record.landing or Landing())
    if found is not None:
        return found.what is None and due == rules.session_step(record)
    lined = merge.lined(record, world)
    if lined.step != merge.STEP or lined.by != merge.OWNER:
        return False
    return due in {lined, merge.front_wait(record, world)}


def repaired(context: Context, *, tip: str, proofs: Proofs) -> Repaired:
    """Write his repair of the proposed tip `tip` on his word, which `proofs` check: a new
    repair, with the start of its builder's span when his word gives what to repair; or his
    words on his repair of that tip that waited for them, with the start of that span."""
    record = context.record
    landing = record.landing or Landing()
    asked = proposed_at(record, tip)
    found = rules.running(landing)
    if found is None:
        made = begun(context, tip, proofs.merge, since(landing, asked))
    else:
        made = filled(context, found, proofs.what)
    return Repaired(repair=made, review=review_of(context))


def proposed_at(record: Record, tip: str) -> Moment:
    """The moment of the proposal of the tip `tip`; refused when `tip` is not the proposed
    tip of the task."""
    proposed = (record.landing or Landing()).proposed
    if proposed is not None and proposed.tip == tip:
        return proposed.at
    slug = record.task.slug
    raise Refusal(
        "repair-tip",
        f"{tip} is not the proposed tip of {slug}: the owner repairs the tip Lem put to him "
        "at the merge call",
        f"lem land next {slug} names the step and its tip",
    )


def begun(context: Context, tip: str, hear: HearWords, moment: Moment) -> OwnerRepair:
    """Write his new repair of `tip`, with his word that `hear` checks against the moment Lem
    put his merge of it to him (`moment`), and the start of its builder's span when his word
    gives what to repair."""
    record = context.record
    heard = hear(act_of(record.task.slug, tip, moment, pick=PICK))
    made = OwnerRepair(
        tip=tip, what=heard.words, at=context.world.now, proof=heard.word
    )
    context.write(record, partial(rules.begun, repair=made))
    return made


def filled(context: Context, found: OwnerRepair, hear: HearWords) -> OwnerRepair:
    """Write his words on his repair `found`, which waited for them, with his word that `hear`
    checks against its moment, and the start of its builder's span; refused when his answer
    gives no words."""
    record = context.record
    act = act_of(record.task.slug, found.tip, taken(found), pick=None)
    heard = hear(act)
    if heard.words is None:
        raise Refusal(
            "repair-words",
            f"the owner's answer gives no words of what to repair on {found.tip}: no builder "
            "starts",
            "give his answer to the question of what to repair with --reply, or a sentence "
            "he typed with --typed",
        )
    now = context.world.now
    change = partial(rules.filled, what=heard.words, proof=heard.word, now=now)
    context.write(record, change)
    return replace(found, what=heard.words, proof=heard.word)


def told(slug: str, outcome: object) -> Next | None:
    """After his repair with his words: its builder, with his words as its job and the merge
    agent's review."""
    if not isinstance(outcome, Repaired) or outcome.repair.what is None:
        return None
    review, what = outcome.review, outcome.repair.what
    return Next(
        act="spawn",
        job=STEP,
        command=f"lem land next {slug}",
        paths=() if review is None else (review,),
        why=(
            f"a builder makes the owner's repair at the merge, as {JOB} says, from his "
            f"words: {what!r}; it commits on the task's branch. Its span "
            f"started with this step. When it replies with a commit, lem land next {slug} "
            f"names the new round: run lem land start {slug} first, and only then lem task "
            f'span {slug} builder end --job "{rules.BUILDER}", then the rest of the round: '
            f"the checks, one review round and a fresh merge agent on the new tip. When it "
            f'committed nothing, lem land repair {slug} --none "REASON" ends the repair and '
            f"its span with the builder's reason, and the owner's merge of the tip is his again"
        ),
    )


def said(outcome: object, _due: Due) -> str | None:
    """The session's line of a Repair with no words of his, which starts no builder."""
    if isinstance(outcome, Repaired) and outcome.repair.what is None:
        tip = outcome.repair.tip
        return (
            f"the owner answered Repair on {tip} with no words of what to "
            "repair: no builder starts, and the question of what to repair waits for his "
            "answer in the task's thread."
        )
    return None


def run(folder: Path, slug: str, tip: str, proofs: Proofs) -> Envelope:
    """`lem land repair SLUG --tip TIP --typed SENTENCE|--reply ID`."""
    hooks = merge_step.Hooks(told=partial(told, slug), admits=his_merge, said=said)
    act = partial(repaired, tip=tip, proofs=proofs)
    return merge_step.landed(folder, slug, STEP, act, hooks)
