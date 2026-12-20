"""The proof of the owner's word on the landing's acts in his name: his merge (`lem land merge
--by owner`) and his answer to the review's stop (`lem land answer`). Each act is checked under
its lock, on the record read again: the merge under the merge lock, before the owner's word
over a kept intent is noted (`merge_word.heard`) and before any refusal keeps his approval
(`merge_standing.kept`, `front_kept.kept`, `behind_kept.behind`); the answer under the task's
step lock, before it files anything or keeps the answer that the grant of his approval reads
(`stop_grant.granted`). The moment Lem put the act to him is read from that record: for a
merge, the proposal or a later refusal, merge call, repair or end of a repair. A typed word
also answers the latest settled review. For the answer, the stop's hold, or the stopped
round where the hold is not on the task. The command line gives the check (`Hear`): the proof
the call carries, read against the act (`app/owner/word.py`, `heard`), with his note for a
Repair at the stop (`StopHear`). The merge agent's merge,
his standing merge carried out, and the reconcile of a kept intent that makes no new call take
no proof.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.owner import word
from lem.kernel.errors import Refusal
from lem.model.landing import (
    merge_standing,
    mergeread,
    owner_repair,
    review_run,
    review_stop,
)
from lem.records.landing.record import Landing
from lem.records.owner_word import shown

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.landing.merge_asked import Asked
    from lem.records.base import Moment
    from lem.records.landing.record import StopWord
    from lem.records.owner_word import OwnerWord
    from lem.records.record import Record

type Hear = Callable[[word.Act], OwnerWord]
# The check of an answer at the review's stop: his word, or his word with his own words beside
# it (`word.heard_words`), which a Repair keeps as his note.
type StopHear = Callable[[word.Act], OwnerWord | word.Heard]


def unheard(act: word.Act) -> OwnerWord:
    """The check of a call that carries no proof: refused, with both proofs named."""
    raise word.missing(act)


def merge_since(landing: Landing) -> Moment | None:
    """The moment Lem put the merge to the owner: the proposal, or a later refusal or merge
    call on record, or his newest repair of the proposed tip and its end with no commit, since
    his Repair answered each word of his before it; None with no proposal, which the merge
    refuses by itself."""
    proposed = landing.proposed
    if proposed is None:
        return None
    later = [one.at for one in (landing.refused, landing.intent) if one is not None]
    repaired = owner_repair.of_tip(landing)
    if repaired is not None:
        later.append(repaired.at)
        if repaired.ended is not None:
            later.append(repaired.ended.at)
    return max((proposed.at, *later))


def proven(record: Record, asked: Asked, hear: Hear) -> Asked:
    """`asked` with the proof of the owner's own word for the proposed tip, as `hear` checks
    it; as it is for the merge agent's merge and his standing merge carried out, which take
    none, and with no proposal, which the merge refuses by itself."""
    landing = record.landing or Landing()
    since = merge_since(landing)
    if not merge_standing.word(asked) or since is None or landing.proposed is None:
        return asked
    slug, tip = record.task.slug, landing.proposed.tip
    proof = hear(
        word.Act(
            task=slug,
            kind="merge",
            since=since,
            what=f"the merge of {slug} at {tip}",
            pick="Merge",
        )
    )
    if proof.source == "typed" and not proof.standing:
        check_typed(landing, slug, proof)
    return replace(asked, proof=proof)


def check_typed(landing: Landing, slug: str, proof: OwnerWord) -> None:
    """A sentence from the task's session must follow the latest settled review of this
    tip. An Inbox reply instead binds the review its question showed (`owner_offer`)."""
    read = mergeread.latest(landing)
    if read is not None and proof.at <= read.at:
        raise Refusal(
            "owner-word-typed",
            f"the owner typed his answer at {proof.when()}. It must come after "
            f"the latest merge review of {slug} at {shown(read.at)}",
            "give a sentence he typed after that review with --typed, or his reply "
            "to its Inbox question with --reply",
        )


def stop_since(record: Record, number: int) -> Moment:
    """The moment Lem put the stop of round `number` to the owner: the stop's hold on the
    task, else the stopped round's own moment; its caller refused an answer to no stop."""
    landing = record.landing or Landing()
    found = review_run.stop(landing)
    hold = None if found is None else review_stop.current(record.task, found)
    if hold is not None:
        return hold.since
    return review_run.rounds(landing)[number - 1].at


def stop_act(record: Record, number: int, answer: StopWord) -> word.Act:
    """The act of his `answer` to the stop of round `number`, put to him at the stop's
    moment; a Repair, which starts a builder, only from the task's own session (`held`)."""
    slug = record.task.slug
    return word.Act(
        task=slug,
        kind="stop",
        since=stop_since(record, number),
        what=f"the answer {answer} to the stop of {slug} at review round {number}",
        pick=answer.capitalize(),
        held=answer == "repair",
    )


def stop_heard(
    record: Record, number: int, answer: StopWord, hear: StopHear
) -> OwnerWord:
    """The owner's word for his `answer` to the stop of round `number`, as `hear` checks it
    against the stop's moment: his typed sentence or his reply that picks that answer."""
    return stop_words(record, number, answer, hear).word


def stop_words(
    record: Record, number: int, answer: StopWord, hear: StopHear
) -> word.Heard:
    """The owner's word for his `answer` to the stop of round `number`, as `stop_heard` checks
    it, with his own words beside it when `hear` gives them (none for a bare pick)."""
    found = hear(stop_act(record, number, answer))
    return found if isinstance(found, word.Heard) else word.Heard(word=found)
