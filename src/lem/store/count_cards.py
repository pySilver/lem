"""The lines of `questions.jsonl` for a card that a write of a task's record asked or ended, a
decision that a level of the ladder took without the owner, and his merge."""

from typing import TYPE_CHECKING

from lem.records.counted import Asked, Ended, Settled
from lem.records.landing.record import Landing
from lem.store.count_words import answered, one_line, seconds, taken

if TYPE_CHECKING:
    from collections.abc import Iterator
    from datetime import datetime

    from lem.records.counted import How, Line
    from lem.records.landing.merge import Merged
    from lem.records.landing.propose import MergeRead
    from lem.records.questions import Answer, Question
    from lem.records.record import Record
    from lem.records.task import Task

CARD = "card"
MERGE = "merge"


def cards(before: Task, after: Task) -> Iterator[Line]:
    """A card the write asked, and a card it ended: his answer, a pick by time, a close."""
    known = {one.id for one in before.questions}
    for card in after.questions:
        if card.topic == CARD and card.id not in known:
            words = one_line(card.question)
            yield Asked(
                at=card.asked, task=after.slug, id=card.id, on=CARD, words=words
            )
    for card, answer in answered(before, after):
        if card.topic == CARD:
            yield card_end(after.slug, card, answer)


def card_end(slug: str, card: Question, answer: Answer) -> Ended:
    """The end of a card by `answer`."""
    return Ended(
        at=answer.at,
        task=slug,
        id=card.id,
        on=CARD,
        how=how_of(answer),
        waited=seconds(card.asked, answer.at),
        words=one_line(answer.label, answer.note),
    )


def how_of(answer: Answer) -> How:
    """How `answer` ended its card: closed, dismissed, taken by time, or his answer."""
    if answer.option == "closed":
        return "closed"
    if answer.option == "dismissed":
        return "dismissed"
    return "answered" if answer.decision is None else "taken"


def settled(before: Task, after: Task) -> Iterator[Settled]:
    """Each decision the write added that a level took without the owner."""
    for one in taken(before, after):
        if one.by != "owner":
            words, chose = one_line(one.what), one_line(one.chose)
            yield Settled(
                at=one.at, task=after.slug, by=one.by, words=words, chose=chose
            )


def asked_merge(slug: str, read: MergeRead, why: str) -> Asked:
    """His merge, which the landing's rules gave him, for `why`, after the merge agent's
    `read`."""
    words = one_line(f"{why}.", read.why)
    key = f"{MERGE}:{read.tip}"
    return Asked(at=read.at, task=slug, id=key, on=MERGE, words=words)


def merged(before: Record, after: Record) -> Iterator[Ended]:
    """His merge, once the write records it, from the first read of the tip he merged."""
    landing = after.landing or Landing()
    was = before.landing or Landing()
    done = landing.merged
    if done is None or done.by != "owner" or was.merged:
        return
    reads = [one.at for one in landing.reads if one.tip == done.merged_head]
    if reads:
        yield merge_end(after.task.slug, done, reads[0])


def merge_end(slug: str, done: Merged, since: datetime) -> Ended:
    """The end of his merge `done`, which waited from `since`."""
    return Ended(
        at=done.at,
        task=slug,
        id=f"{MERGE}:{done.merged_head}",
        on=MERGE,
        how="merged",
        waited=seconds(since, done.at),
    )
