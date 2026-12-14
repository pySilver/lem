"""The proof of the owner's word on a start again
(`docs/plans/2026-12-14-start-again-with-what-was-learned.md`,
task 3; criterion 1, decisions 2 and 7 of the plan, 7 and 8 of the task's record).

The act's moment is the newest of the breaker's stop, while one waits, and the newest ask of the
start again in `again.json`: his word counts only after it (`app/owner/word.py`). With a breaker
newest, his reply must pick Start again on Lem's question of the breaker, which the command
reads from the board's record of the Inbox; with an ask of the start again newest, his reply must
pick Start again on that ask's question, and an ask with no question (one a refusal wrote, or a
line of a talk) takes his typed word alone. A reply proves it only when Start again is among the
options he picked: his own words in the Other field, or his answer in words ("Start again?"),
pick nothing. With neither, Lem did not put the start again to him, and nothing proves it:
`--ask` puts it first. A typed word must be one of the start again's own sentences
(`model/task/again_words.py`).
"""

import os
from typing import TYPE_CHECKING, NamedTuple

from lem.app.asks import inbox
from lem.app.owner import word, word_reply
from lem.kernel.errors import Refusal
from lem.model.owner.sentences import folded
from lem.model.task import again_words
from lem.ports.plannotator_messages import Put
from lem.records.holds import BreakerHold

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.again import Again, Asked
    from lem.records.base import Moment
    from lem.records.owner_word import OwnerWord
    from lem.records.record import Record

# The option of Lem's question that the start again carries out.
PICK = "Start again"
# A call's proof: its `--typed` and its `--reply`, each None when not given.
type Proof = tuple[str | None, str | None]


class Asking(NamedTuple):
    """When Lem put the start again to the owner, the question his reply must answer, and
    whether it was the start again's own ask."""

    since: Moment
    put: Put | None
    own: bool


def put_of(ask: Asked) -> Put | None:
    """The question of an ask of the start again in the owner's Inbox; None for one with no
    question."""
    if ask.thread_id is None or ask.message_id is None:
        return None
    return Put(thread_id=ask.thread_id, message_id=ask.message_id, key=ask.key)


def stopped(record: Record, breaker: Put | None) -> Asking | None:
    """The breaker's stop while one waits, with Lem's question of it `breaker`."""
    hold = record.task.hold
    if not isinstance(hold, BreakerHold):
        return None
    return Asking(since=hold.since, put=breaker, own=False)


def newest(found: Again) -> Asking | None:
    """The newest ask of the start again, or None."""
    if not found.asks:
        return None
    ask = found.asks[-1]
    return Asking(since=ask.at, put=put_of(ask), own=True)


def asking_of(record: Record, found: Again, breaker: Put | None) -> Asking | None:
    """The newest of the breaker's stop, while one waits (with `breaker`, Lem's question of it),
    and the newest ask of the start again; None when there is neither."""
    stop = stopped(record, breaker)
    own = newest(found)
    if stop is None or own is None:
        return stop or own
    return own if own.since >= stop.since else stop


def unasked(slug: str) -> Refusal:
    """The refusal of a start again that Lem did not put to the owner."""
    return Refusal(
        "again-unasked",
        f"no breaker of {slug} waits and Lem did not put its start again to the owner, so no "
        "word of his proves it: his word from before counts for nothing",
        f"put it to him first with lem task again {slug} --ask, then give his answer after it",
    )


def act_of(slug: str, asking: Asking) -> word.Act:
    """The act of the start again of `slug`, since Lem put it to the owner."""
    return word.Act(
        task=slug,
        kind="question" if asking.own else "breaker",
        since=asking.since,
        what=f"the start again of {slug}",
        pick=PICK,
    )


def picked(folder: Path, act: word.Act, reply: str, put: Put | None) -> OwnerWord:
    """The owner's word that his reply `reply` gives on Lem's question `put`, as the check of
    his reply reads it, when Start again is among the options he picked; refused when it is
    only in his own words."""
    port = inbox.bound(folder, os.environ)
    said, sent = word_reply.replied(act, reply, put, port)
    labels = {folded(label) for answer in sent for label in answer.selected}
    if folded(PICK) not in labels:
        raise word_reply.refused(
            act,
            f"the owner's reply {reply} picks no option {PICK!r}: his own words beside the "
            "options prove no start again",
        )
    return said


def spoken(folder: Path, slug: str, asking: Asking, proof: Proof) -> OwnerWord:
    """The owner's word that `proof` gives for the act `asking` names, as the check of his word
    reads it; a reply alone counts only with Start again among his picks."""
    typed, reply = proof
    act = act_of(slug, asking)
    if typed is None and reply is not None:
        return picked(folder, act, reply, asking.put)
    proved = word.Given(typed=typed, reply=reply, put=asking.put)
    return word.heard(act, proved, folder=folder, environ=os.environ)


def heard(
    folder: Path, record: Record, found: Again, given: tuple[Proof, Put | None]
) -> OwnerWord:
    """The owner's word that the call's proof gives for the start again of the task of
    `record` (`given`: the proof, and Lem's question of the breaker that waits)."""
    slug = record.task.slug
    asking = asking_of(record, found, given[1])
    if asking is None:
        raise unasked(slug)
    said = spoken(folder, slug, asking, given[0])
    refused = again_words.refusal(said, slug, own_ask=asking.own)
    if refused is not None:
        raise refused
    return said
