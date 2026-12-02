"""A pick by time, taken by the card's own waiter (`cli/ask/waiting.py`), the one place that
also takes the owner's act on the card: on a poll with no act of his, it asks the rule
(`model/owner/pick.py`, through `watch.py`) whether the card is due, whether it is this
session's newest card, and whether he was quiet. Then it claims the card's page: it answers the
page with Lem's own value while the session shows it (`Overlay.claim`), so that no act of his
can come after its last look, and an act of his that came first makes the claim fail and stands.
Only then does it end the card through the same answer transaction as his answer
(`ends.finish`), with the pick's decision in that one write, and write the event's document
with the facts it holds (`event_text.py`). The criteria page before his yes is not a choice of
an option: its pick approves the criteria without him and closes the page, in one write
(`app/criteria/by_time.py`). A claimed card whose write is refused (the task left the rule's
reach in that moment) is closed, so that its session asks again. A card with no live waiter is
never taken.
"""

from typing import TYPE_CHECKING

from lem.app.asking import ends, event_text, saved
from lem.app.criteria import by_time as criteria_by_time
from lem.app.sessions import log
from lem.kernel.errors import Refusal
from lem.model.owner import picked
from lem.records.questions import Answer, Question

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime
    from pathlib import Path

    from lem.app.asking.shape import Card, Option
    from lem.app.asking.watch import Claim, Watch

type Payload = ends.Payload
# Lem's own value with which a waiter claims a card's page: the page's outcome then names Lem, and
# no act of the owner can come after it.
CLAIM = '{"status": "lem-pick"}'


def took(
    watch: Watch, folder: Path | None, page: str, claim: Callable[[], Claim]
) -> bool:
    """Whether a pick by time ended the card `page` of the task in `folder` now: it is due,
    it is this waiter's session's card, it has one recommended option or is the criteria
    page, the owner was quiet, and the waiter claimed its page (`claim`). A card of no task is
    never taken."""
    if folder is None:
        return False
    now = watch.now()
    found = watch.due(folder, page, now)
    if found is None:
        return False
    card = saved.metadata(folder, page)
    option = None if found.criteria else recommended(card)
    ours = (found.criteria or option is not None) and log.same(
        card.session, watch.session
    )
    if not ours or not watch.claimed(now, page, claim):
        return False
    if option is None:
        return approved(folder, found.asked, now)
    return ended(folder, found.asked, card, option, now)


def approved(folder: Path, asked: Question, now: datetime) -> bool:
    """Approve the criteria without the owner and close their page, in one write; a page
    whose write is refused is closed as a card's is."""
    if criteria_by_time.approved(folder, asked, now):
        return True
    return closed(folder, asked, now)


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
        return closed(folder, asked, now)
    if won and kept.decision is not None:
        event_text.written(folder, card, kept.decision)
    return True


def closed(folder: Path, asked: Question, now: datetime) -> bool:
    """Close a card whose page Lem claimed and whose pick was refused, as `lem ask close`
    does; whether a close or an earlier end is on record."""
    answer = Answer(option="closed", label="The answer", source="session", at=now)
    try:
        ends.finish(folder, asked, answer, {"status": "closed"})
    except Refusal:
        return False
    return True


def payload_of(card: Card, option: Option) -> Payload:
    """The answer as the page sends a pick of `option`."""
    prompt = card.prompts[0]
    chose = {"selected": [option.id], "labels": [option.label], "text": ""}
    return {"status": "answered", "answers": {prompt.id: chose}}


def chosen_of(card: Card, option: Option) -> picked.Chosen:
    """The recommended option as the pick's decision keeps it, with every option's label."""
    labels = tuple(one.label for one in card.prompts[0].options)
    return picked.Chosen(label=option.label, why=option.why or "", options=labels)
