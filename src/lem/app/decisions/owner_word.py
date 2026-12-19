"""The proof of the owner's word on a decision in his name, `lem decisions log --by owner`. His
help on a breaker needs his word given after the breaker stopped the task. His reply proves
only the option he picked on Lem's question of the breaker, which `--chose` must name; a pick
of Help names no choice and ends no stop, and the decision of the talk that follows takes the
sentence he typed. A Start again must end the task. Refuse it here with `lem task again SLUG`
since a decision would lift the hold (`model/task/again_words.py`).

Outside a breaker a typed message may precede the open (`ANY_TIME`). A reply proves a pick or a
whole sentence of a note on a task ask. Bind it to that receipt (`app/owner/asked_reply.py`).
Lem does not read whether a sentence he typed means `--chose`: the decision keeps his whole
message beside it in the task's record (`Taken.proof`); the pull request shows only the quote.
"""

import shlex
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.owner.word import Act
from lem.kernel.errors import Refusal
from lem.model.decisions import log
from lem.model.owner.sentences import folded
from lem.model.task.again_words import STARTS
from lem.records.decisions import Breaker
from lem.records.holds import BreakerHold

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.records.base import Moment
    from lem.records.owner_word import OwnerWord
    from lem.records.record import Record

# The check of the proof of the owner's word for an act (`cli/owner_word.py`, `hear`).
type Hear = Callable[[Act], OwnerWord]
# The moment of a word of his that Lem did not put to him: any time.
ANY_TIME = datetime.fromtimestamp(0, tz=UTC)
# The pick of his reply on a breaker that asks for a talk, and names no choice.
HELP = "help"


def since_of(record: Record, number: int) -> Moment:
    """When Lem put the decision on breaker `number` to the owner: its stop, which its hold
    names while it waits."""
    task = record.task
    hold = task.hold
    if isinstance(hold, BreakerHold) and hold.number == number:
        return hold.since
    stops = (one.at for one in task.decisions if isinstance(one, Breaker))
    return max(stops, default=task.opened)


def act_of(asked: log.Logged, record: Record) -> Act:
    """The act of the decision `asked` in the owner's name, on the record as it is; one that
    needs the session of its task when the call says so (`Logged.held`, `--task-session`)."""
    slug = record.task.slug
    number = asked.breaker
    if number is None:
        return Act(
            task=slug,
            kind="question",
            since=ANY_TIME,
            what=f'the owner\'s decision "{asked.chose}" on {slug}',
            pick=asked.chose,
            note_proves=True,
            held=asked.held,
        )
    return Act(
        task=slug,
        kind="breaker",
        since=since_of(record, number),
        what=f"the owner's decision on breaker {number} of {slug}",
        pick=asked.chose,
        held=asked.held,
    )


def heard(asked: log.Logged, record: Record, hear: Hear) -> log.Logged:
    """The decision `asked` in the owner's name with the proof of his word that `hear` checks
    since Lem put it to him; refused on a breaker that does not wait, when the proof does not
    hold, when his reply picked Help, or when his word on a breaker is Start again, which
    `lem task again` carries out."""
    if asked.breaker is not None:
        log.helpable(record.task, asked.breaker)
    act = act_of(asked, record)
    proof = hear(act)
    if proof.source == "reply" and folded(proof.quote) == HELP:
        raise Refusal(
            "owner-word-help",
            f"the owner's reply picks Help on {act.what}, which asks for a talk and names no "
            "choice: no decision was logged, and the stop stands",
            "talk with the owner, then log the decision of that talk with one whole sentence "
            "he typed, --typed SENTENCE",
        )
    if asked.breaker is not None and starts_again(asked, proof):
        raise again(act, record.task.slug, proof)
    return replace(asked, proof=proof)


def starts_again(asked: log.Logged, proof: OwnerWord) -> bool:
    """Whether the decision `asked` chose Start again in any of its own sentences, or his
    reply `proof` picked it."""
    picked = folded(proof.quote) if proof.source == "reply" else None
    return not STARTS.isdisjoint({folded(asked.chose), picked})


def again(act: Act, slug: str, proof: OwnerWord) -> Refusal:
    """The refusal of his Start again logged as a decision on a breaker, with the command that
    carries it out and the same proof."""
    given = (
        ("--reply", proof.reply or "")
        if proof.source == "reply"
        else ("--typed", proof.quote)
    )
    command = shlex.join(("lem", "task", "again", slug, *given))
    return Refusal(
        "owner-word-again",
        f"the owner's word on {act.what} is Start again, which ends the task and opens it "
        "anew: no decision was logged, and the stop stands",
        f"start the task again with the same proof: {command}",
    )
