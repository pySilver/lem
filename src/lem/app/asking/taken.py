"""A pick by time of a card (`model/owner/pick.py`): its recommended option is written where the
card's own wait reads an answer, as the page would have sent it, so that `lem ask` ends with it
and the task's session goes on as after the owner's own answer (`cli/ask/card_wait.py`).

The answer's payload is kept first, under its own moment, then the answer and the pick's
decision in one write of the task's record. The write takes the card only while it is still
open: an answer of the owner's that came first stands, and the pick is refused.
"""

from typing import TYPE_CHECKING

from lem.app.asking import keys, receipts, saved, updates
from lem.kernel.errors import Refusal
from lem.model.owner import pick, picked

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.app.asking.shape import Card, Option
    from lem.records.decisions import Taken
    from lem.records.questions import Question
    from lem.records.record import Record

type Payload = receipts.Payload


def take(folder: Path, asked: Question, now: datetime) -> Taken:
    """Take the recommended option of the card `asked` of the task in `folder`, and give the
    pick's decision. Refused for a card with no one recommended option, and for one that is no
    longer open."""
    chosen = kept(folder, asked, now)
    record = updates.changed(
        folder, lambda read: taken_now(read, asked.id, chosen, now)
    )
    found = saved.named(record, asked.id)
    decision = picked.of(record.task, found) if found else None
    if decision is None:
        raise Refusal(
            "pick", f"{asked.id} was not taken", "the next look reads it again"
        )
    return decision


def kept(folder: Path, asked: Question, now: datetime) -> picked.Chosen:
    """The card's recommended option, with its answer kept as the page sends a pick of it."""
    page = asked.id.removeprefix("card:")
    card = saved.metadata(folder, page)
    option = recommended(card, asked)
    copies = keys.copies(folder, page)
    at = receipts.kept(copies, now, payload_of(card, option))
    return picked.Chosen(
        label=option.label, why=option.why or "", options=labels_of(card), at=at
    )


def labels_of(card: Card) -> tuple[str, ...]:
    """The label of each option of the card's one question."""
    return tuple(one.label for one in card.prompts[0].options)


def recommended(card: Card, asked: Question) -> Option:
    """The card's one recommended option; refused for a card of several questions or with no
    one recommended option."""
    marked = [
        option
        for prompt in card.prompts
        for option in prompt.options
        if option.recommended
    ]
    if len(card.prompts) != 1 or len(marked) != 1:
        raise Refusal(
            "pick-card",
            f"{asked.id} has not one question with one recommended option, so no pick takes it",
            "it waits for the owner's answer",
        )
    return marked[0]


def payload_of(card: Card, option: Option) -> Payload:
    """The answer as the page sends a pick of `option`."""
    prompt = card.prompts[0]
    chose = {"selected": [option.id], "labels": [option.label], "text": ""}
    return {"status": "answered", "answers": {prompt.id: chose}}


def taken_now(record: Record, key: str, chosen: picked.Chosen, now: datetime) -> Record:
    """The record with the pick, while the card `key` is still open past the owner's yes."""
    asked = saved.named(record, key)
    if asked is None or not pick.takeable(record.task, asked):
        slug = record.task.slug
        raise Refusal(
            "pick-late",
            f"{key} of {slug} no longer waits for an answer",
            "the answer on record stands",
        )
    return picked.taken(record, asked, chosen, now)
