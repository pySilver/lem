"""A question to the owner (the criteria's wait, a plan, a breaker, a skip, or a card of Lem
0.4.19, which no later release writes), and his answer: the first answer counts (`answers.py` on
`main`).

A question's id names the question and the moment it was asked, so a question asked again is a
new one; an answer carries the id and the digest the owner was shown, and an answer to an older
question or of another digest is refused.
"""

from typing import Literal

from lem.records.base import Frozen, Moment

type Topic = Literal["plan", "breaker", "skip", "criterion", "card"]


class OtherNotes(Frozen, frozen=True, kw_only=True):
    """The owner's other notes to read around the message that proved his No, one
    entry per reply in thread order. An empty set speaks only for the source
    of the proof."""

    before: tuple[str, ...] = ()
    after: tuple[str, ...] = ()


class Answer(Frozen, frozen=True, kw_only=True):
    """His answer and its source. For the criteria `came` names the place while `source` stays
    `session` for older readers. A No can keep only a quote in `note`, so check every source
    even with `context`. Keep old board answers and picks by time so `store.tasks.every` can
    read every task.
    """

    option: str
    label: str
    note: str | None = None
    source: Literal["board", "session", "card"]
    via: Literal["local", "door"] | None = None
    device: Literal["phone", "computer"] | None = None
    agent: str | None = None
    at: Moment
    decision: int | None = None
    came: Literal["page", "inbox", "typed"] | None = None
    context: str | None = None
    other_notes: OtherNotes | None = None


class Question(Frozen, frozen=True, kw_only=True):
    """What the question showed, its digest and the owner's answer. Keep `meanwhile`, `undo` and
    `irreversible` to write a card of Lem 0.4.19 back whole. A pick by time needed a way to undo
    the step and could never take a destructive one.
    """

    id: str
    topic: Topic
    question: str
    options: tuple[str, ...]
    note: str | None = None
    digest: str | None = None
    asked: Moment
    answer: Answer | None = None
    took_effect: str | None = None
    meanwhile: str | None = None
    undo: str | None = None
    irreversible: str | None = None
