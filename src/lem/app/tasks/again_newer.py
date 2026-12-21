"""Which ask of a start again replaced the question of another, and whether the owner's reply
came after it: what ends his pick on an older question (`again_picks.py`).

The asks go in the order they went out (`again_order.ordered`). The ask that replaced a
question is the next one that holds another message (`again_order.newer_of`, which the refusal
of his reply reads too): a newer question, a talk's line, or the ask with no question that a
refusal writes when it spends his word. His reply came after it when the Inbox took it after
that question, or after that ask's moment when it has none.
"""

from typing import TYPE_CHECKING

from lem.app.tasks.again_order import newer_of, ordered, places_in

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.ports.plannotator_threads import Thread, ThreadMessage
    from lem.records.again import Again, Asked


def paired(
    found: Again, threads: Mapping[str, Thread]
) -> tuple[tuple[Asked, Asked | None], ...]:
    """Each ask of `found` in the order they went out by `threads`, with the ask that replaced
    its question, or None."""
    places = places_in(tuple(threads.values()))
    asks = ordered(found, places)
    newer = (newer_of(asks, index) for index in range(len(asks)))
    return tuple(zip(asks, newer, strict=True))


def sent_after(reply: str, newer: Asked, messages: Mapping[str, ThreadMessage]) -> bool:
    """Whether his reply `reply` among `messages` came after the ask `newer`; a reply the
    thread does not hold counts as after, so that its run still says why it is refused."""
    said = messages.get(reply)
    if said is None:
        return True
    question = messages.get(newer.message_id or "")
    since = newer.at if question is None else question.created_at
    return said.created_at > since
