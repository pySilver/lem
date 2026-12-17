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
    """His answer: the option and its label, his note, from where and on what, and when; or
    the recommended option of a card that a pick by time of Lem 0.4.19 took when he did not
    answer, with the number of that pick's decision (`decision`; its `source` is `session`),
    which no later release writes and each still reads. `board`, with
    `via`, `device` and `agent`, is an answer that the board of Lem 0.4.6 took: no release after
    it writes one, and the value stays so that an ended or stopped task of that release still
    reads (`store.tasks.every` refuses a step when one record does not). `came` says where an
    answer to the criteria's wait came from, a page at the Mac, the Inbox or the terminal, beside
    `source`, which stays `session` for each so that the release before reads it. For a No to
    the criteria, `note` can be just the quote that proved it. `context` keeps the message
    he typed or his words in the matching Inbox reply. The session checks all
    sources of that question even with `context` and `other_notes` present."""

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
    """A question: its id, topic and words, the options, the note shown with it, the digest of what
    it shows, when it was asked, and his answer once he gave one; a card asked past his yes also
    keeps the line of what waits for its answer (`meanwhile`), and a card asked before it has none;
    and how a later "no" of his undoes the step that follows its recommended option (`undo`), which
    let a pick by time take it, or what that step destroys while the build runs (`irreversible`),
    which never did. Only a card of Lem 0.4.19 holds these three, and they stay so that its record
    reads and is written back whole (the two-release rule)."""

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
