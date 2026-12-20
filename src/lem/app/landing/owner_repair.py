"""`lem land repair SLUG --tip TIP --typed SENTENCE|--reply ID`: the owner's repair at the merge
call on the proposed tip TIP, the act in his name (`model/landing/owner_repair.py`). The proof
of his word has its moment at the newest of the proposal or a later refusal or merge call
(`owner_proof.merge_since`), the merge agent's newest settled read of TIP, and the end of his
newest repair of TIP: one word starts one builder. On a question that showed the merge agent's
fix, his Repair sends that fix, with his note when he wrote one (`word.heard_words`), only while
the read that question showed counts (`repair_offer`); with no fix, a Repair with no words waits
for what to repair or his Back. The builder's span starts with its job in one write. When
the builder commits, `lem land next` names the new round; with no commit, `lem land repair SLUG
--none "REASON"` ends the repair and the span (`owner_repair_end.py`), and the merge is his.
"""

from functools import partial
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.landing import merge_step, owner_offer, owner_proof
from lem.app.landing.mergeread import REVIEW
from lem.app.owner import word
from lem.kernel.envelope import Envelope, Next
from lem.kernel.errors import Refusal
from lem.model.landing import counted_read, merge, merge_evidence, mergeread
from lem.model.landing import owner_repair as rules
from lem.records.base import Frozen
from lem.records.landing.record import Landing
from lem.records.landing.repair import OwnerRepair, RepairEnded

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
# The option of the merge question that his repair carries out.
PICK = "Repair"


class Proofs(msgspec.Struct, frozen=True, kw_only=True):
    """The check of the proof of his word the call carries: against the merge question of the
    tip (`merge`, his Repair), and against the question of what to repair (`what`, his answer
    there), each with his own words beside his word; with a reply, the identity of the read
    the merge question showed (`shown`)."""

    merge: HearWords
    what: HearWords
    shown: str | None = None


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
        held=True,
    )


def review_of(context: Context) -> str | None:
    """The merge agent's review of the read that counts on origin's base as it is now, by its
    whole path; None with no such read."""
    read = counted_read.counted(context.record, context.world)
    if read is None:
        return None
    return str(context.folder / (read.review or REVIEW))


def current(context: Context, landing: Landing) -> bool:
    """A refusal can outlive a push or a change of target. Check the proposal again.
    A call with no answer needs reconciliation before a builder can start."""
    record, world = context.record, context.world
    proposed, pull = landing.proposed, world.pull
    if landing.intent or not proposed or not pull:
        return False
    if pull.behind or pull.merge_status in {"BEHIND", "DIRTY"}:
        return False
    return not (
        merge_evidence.changed_tip(record, proposed, world.tip)
        or merge_evidence.forge_side(record, world, proposed)
    )


def his_merge(context: Context, due: Due) -> bool:
    """A refusal can give the owner the merge even when the reader said merge.
    A wait for GitHub or another task keeps the merge with whoever had it."""
    record, world = context.record, context.world
    landing = record.landing or Landing()
    found = rules.running(landing)
    if found is not None:
        return found.what is None and due == rules.session_step(record)
    if not current(context, landing):
        return False
    if due.step == merge.STEP:
        return due.by == merge.OWNER
    lined = merge.lined(record, world)
    if lined.step != merge.STEP or lined.by != merge.OWNER:
        return False
    return (
        due == merge.front_wait(record, world)
        or merge_evidence.checks_wait(world, due) is not None
    )


def repaired(context: Context, *, tip: str, proofs: Proofs) -> Repaired:
    """Write his repair of the proposed tip `tip` on his word, which `proofs` check: a new
    repair, with the start of its builder's span when his word gives what to repair; or his
    words on his repair of that tip that waited for them, with the start of that span."""
    record = context.record
    landing = record.landing or Landing()
    asked = proposed_at(record, tip)
    found = rules.running(landing)
    if found is None:
        made = begun(context, tip, proofs, since(landing, asked))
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


def begun(context: Context, tip: str, proofs: Proofs, moment: Moment) -> OwnerRepair:
    """Write his new repair of `tip`, with his word that `proofs` check against the moment Lem
    put his merge of it to him (`moment`), and the start of its builder's span when his word
    gives what to repair or the question he answered showed a fix with no `Check:` (`offered`)."""
    record = context.record
    heard = proofs.merge(act_of(record.task.slug, tip, moment, pick=PICK))
    fix = owner_offer.offered(context, heard, proofs.shown)
    made = OwnerRepair(
        tip=tip, what=heard.words, at=context.world.now, proof=heard.word
    )
    if fix is not None:
        what = heard.words or heard.word.quote
        made = replace(made, what=what, fix=fix, note=heard.words)
    context.write(record, partial(rules.begun, repair=made))
    return made


def filled(context: Context, found: OwnerRepair, hear: HearWords) -> OwnerRepair:
    """Take the answer to the open repair question. Only Back as the whole answer
    returns to the merge question. A longer answer gives the builder its job."""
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
    if heard.words.strip().casefold() == rules.BACK.casefold():
        gone = replace(
            found,
            ended=RepairEnded(
                at=context.world.now, why="the owner went back to the merge question"
            ),
        )
        context.write(record, partial(rules.swapped, old=found, new=gone))
        return gone
    change = partial(
        rules.filled, what=heard.words, proof=heard.word, now=context.world.now
    )
    context.write(record, change)
    return replace(found, what=heard.words, proof=heard.word)


def told(slug: str, outcome: object) -> Next | None:
    """After his repair with his words or a fix: its builder, with the fix and his note, or
    his words, as its job, and the merge agent's review."""
    if not isinstance(outcome, Repaired) or outcome.repair.what is None:
        return None
    review = outcome.review
    return Next(
        act="spawn",
        job=STEP,
        command=f"lem land next {slug}",
        paths=() if review is None else (review,),
        why=owner_offer.job_of(outcome.repair),
    )


def said(outcome: object, _due: Due) -> str | None:
    """The session's line of a Repair with no words of his, which starts no builder."""
    if isinstance(outcome, Repaired) and outcome.repair.what is None:
        tip = outcome.repair.tip
        if outcome.repair.ended is not None:
            return (
                f"No builder started. The merge of {tip} waits for the owner's answer."
            )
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
