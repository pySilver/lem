"""The owner's pick in his Inbox on a card's question, as the card's answer.

His pick ends the card as a pick on the board does (`app/asking/ends.finish`), with `inbox` on
the answer; the card's own command in the session then returns it. A reply that picks none of
the card's options (his own words in place of one, a skip) answers nothing, and the card waits:
Plannotator brings the reply into the session, which answers him there.
"""

from typing import TYPE_CHECKING

from lem.addons.inbox import cards
from lem.app.asking import ends, saved
from lem.records.base import Frozen
from lem.records.questions import Answer

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.asked import Picked
    from lem.addons.inbox.messages import Read
    from lem.addons.inbox.records import Entry
    from lem.app.asking.shape import Card, Prompt
    from lem.app.sessions.here import Here

WORDS = "An answer in words"


class Taken(Frozen, frozen=True, kw_only=True):
    """His answer to the card's one question: the ids and labels of the options he picked,
    and his words (his note, or a text question's answer)."""

    key: str
    selected: tuple[str, ...] = ()
    labels: tuple[str, ...] = ()
    words: str | None = None

    def wire(self) -> dict[str, object]:
        """The answer as the card's page would post it."""
        pick: dict[str, object] = {
            "selected": list(self.selected),
            "labels": list(self.labels),
        }
        if self.words:
            pick[cards.TEXT] = self.words
        return {"status": "answered", "answers": {self.key: pick}}

    def answer(self) -> Answer:
        """The answer on record: the board server's, from the Inbox."""
        return Answer(
            option="answered",
            label=", ".join(self.labels) or WORDS,
            note=self.words,
            source="board",
            inbox=True,
            at=ends.time_of_answer(),
        )


def picked_of(found: Read, message: str) -> Picked | None:
    """His sent answer to the question of `message`, if he sent one."""
    asked = (
        one
        for each in found.thread.messages
        if each.id == message
        for one in each.questions
    )
    sent = (one.answer for one in asked if one.sent_reply_id)
    return next((one for one in sent if one is not None), None)


def take(called: Here, entry: Entry, found: Read) -> None:
    """End the card with his pick in the Inbox, while it waits."""
    sent = entry.sent
    picked = picked_of(found, sent.message_id) if sent else None
    if picked is not None:
        page = cards.page_of(entry.wait.key)
        ended(called.folder(entry.wait.task), page, picked)


def ended(folder: Path, page: str, picked: Picked) -> None:
    """Record his pick on the card `page`; a card he answered first at the Mac or on the
    board keeps that answer."""
    asked = saved.question(folder, page)
    if asked is None or asked.answer is not None:
        return
    made = taken(saved.metadata(folder, page), picked)
    if made is not None:
        ends.finish(folder, asked, made.answer(), made.wire())


def taken(card: Card, picked: Picked) -> Taken | None:
    """His answer to the card, or None for a reply that picks none of its options."""
    if picked.skipped or not cards.askable(card):
        return None
    prompt = card.prompts[0]
    if prompt.mode == cards.TEXT:
        return in_words(prompt, picked)
    return chosen(prompt, picked)


def in_words(prompt: Prompt, picked: Picked) -> Taken | None:
    """His words for a text question."""
    words = (picked.text or picked.other or "").strip()
    return Taken(key=prompt.id, words=words) if words else None


def chosen(prompt: Prompt, picked: Picked) -> Taken | None:
    """The options he picked, each one of the card's; one alone for a single choice."""
    ids = {option.label: option.id for option in prompt.options}
    labels = picked.selected
    known = bool(labels) and all(label in ids for label in labels)
    if not known or (prompt.mode == "single" and len(labels) > 1):
        return None
    picks = tuple(ids[label] for label in labels)
    return Taken(key=prompt.id, selected=picks, labels=labels, words=picked.note)
