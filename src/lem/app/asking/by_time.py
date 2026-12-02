"""A pick by time, taken by the card's own waiter (`cli/ask/waiting.py`), the one place that
also takes the owner's act on the card: on a poll with no act of his, it asks the rule
(`model/owner/pick.py`, through `watch.py`) whether the card is due and he was quiet, and ends
the card through the same answer transaction as his answer (`ends.finish`), with the pick's
decision in that one write. A card with no live waiter is never taken. After the write, Lem
writes the event's document with the facts it holds (`event_text.py`).
"""

from typing import TYPE_CHECKING

from lem.app.asking import ends, event_text, saved
from lem.app.asking.watch import Watch
from lem.kernel import paths
from lem.kernel.errors import Refusal
from lem.model.owner import picked
from lem.records.questions import Answer

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import datetime
    from pathlib import Path

    from lem.app.asking.shape import Card, Option
    from lem.records.questions import Question

type Payload = ends.Payload


def watching(environ: Mapping[str, str]) -> Watch:
    """The watch of a waiter whose process has `environ`, with Lem's home folder it names."""
    return Watch(home=paths.home(environ), environ=environ)


def took(watch: Watch, folder: Path | None, page: str) -> bool:
    """Whether a pick by time ended the card `page` of the task in `folder` now: it is due,
    it has one recommended option, and the owner was quiet right before the write. An act of
    his that came first stands, and a card of no task is never taken."""
    if folder is None:
        return False
    now = watch.now()
    asked = watch.due(folder, page, now)
    if asked is None:
        return False
    card = saved.metadata(folder, page)
    option = recommended(card)
    if option is None or not watch.quiet(now):
        return False
    return ended(folder, asked, card, option, now)


def recommended(card: Card) -> Option | None:
    """The card's one recommended option, of its one question; None for another card."""
    marked = [option for option in card.prompts[0].options if option.recommended]
    one = len(card.prompts) == 1 and len(marked) == 1
    return marked[0] if one else None


def ended(
    folder: Path, asked: Question, card: Card, option: Option, now: datetime
) -> bool:
    """End the card with `option` in the answer transaction, and write the event's document;
    whether this pick was the card's first end."""
    answer = Answer(option="answered", label=option.label, source="session", at=now)
    chosen = chosen_of(card, option)
    payload = payload_of(card, option)
    try:
        won, kept = ends.finish(folder, asked, answer, payload, chosen)
    except Refusal:
        return False
    if won and kept.decision is not None:
        event_text.written(folder, card, kept.decision)
    return won


def payload_of(card: Card, option: Option) -> Payload:
    """The answer as the page sends a pick of `option`."""
    prompt = card.prompts[0]
    chose = {"selected": [option.id], "labels": [option.label], "text": ""}
    return {"status": "answered", "answers": {prompt.id: chose}}


def chosen_of(card: Card, option: Option) -> picked.Chosen:
    """The recommended option as the pick's decision keeps it, with every option's label."""
    labels = tuple(one.label for one in card.prompts[0].options)
    return picked.Chosen(label=option.label, why=option.why or "", options=labels)
