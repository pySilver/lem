"""The proof of the owner's word on a command in his name, checked against the act, its task,
its option and the moment Lem put it to him (`Act`). A typed sentence comes from the session
that runs the command (`word_typed.py`). An Inbox reply answers the very question Lem sent for
the act (`word_reply.py`), which the board's record or the ask's receipt finds (`Given.put`).

For the criteria, `--source page` takes only the answer Lem's own process kept (`word_page.py`).
The check returns the word to keep, or refuses with what it searched. For a Repair it also
gives his words on what to repair (`heard_words`): a typed message that holds only the act's
pick ("repair") gives none, as a reply that picks it with no note gives none.
"""

from typing import TYPE_CHECKING, Literal

from lem.app.asks import inbox
from lem.app.owner import word_reply, word_typed
from lem.app.owner.word_page import Paged, page_word
from lem.kernel.errors import Refusal
from lem.model.owner.sentences import folded
from lem.ports.plannotator_messages import Put
from lem.records.base import Frozen, Moment, Slug
from lem.records.owner_word import OwnerWord, shown
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.ports.plannotator_messages import Replies

# The acts in his name: his merge, his answer to the review's stop, his decision on a breaker,
# his yes or No to the criteria, his answer to a question of the talk, and his repair at the
# merge call (`lem land repair`). Only a merge takes a standing word, typed in a session that
# holds no task: a repair takes its moment in every session.
type Kind = Literal["merge", "stop", "breaker", "criteria", "question", "repair"]


class Act(Frozen, frozen=True, kw_only=True):
    """The act to prove, with its task, moment and option. `reads` allows words without a pick.
    `note_proves` admits a sentence of a note for a decision outside a breaker. `held` requires
    the task's session. A brainstorm companion can prove an answer only to its own ask, by
    `sender`.
    """

    task: Slug
    kind: Kind
    since: Moment
    what: str
    pick: str | None = None
    reads: bool = False
    # The words a criteria change attributes to the owner in his Inbox reply.
    note: str | None = None
    note_proves: bool = False
    held: bool = False
    sender: str | None = None


class Heard(Frozen, frozen=True, kw_only=True):
    """His word for an act, and his own words of what the act should do (`words`): the whole
    message of a typed word, the note on his answer that picks the act's option, or his answer
    to a question with no options; None when his reply gives no such words."""

    word: OwnerWord
    words: str | None = None


class Given(Frozen, frozen=True, kw_only=True):
    """The proof a call gives: a sentence he typed, the id of his reply, or his answer on
    Lem's page of the criteria (`page`); with a reply, the question Lem sent for the act, None
    when it sent none."""

    typed: str | None = None
    reply: str | None = None
    put: Put | None = None
    page: Paged | None = None


def heard(
    act: Act,
    given: Given,
    *,
    folder: Path,
    environ: Mapping[str, str],
    replies: Replies | None = None,
) -> OwnerWord:
    """The owner's word that `given` proves for `act`, read from the workspace `folder` is in;
    `replies` is the Inbox to read his reply from, the workspace's own by default. Refused when
    the call gives no proof, both, or one that does not hold."""
    if given.typed is not None and given.reply is not None:
        raise Refusal(
            "owner-word-two",
            f"{act.what} gives two proofs of the owner's word, --typed and --reply",
            "give one: the sentence he typed with --typed, or the id of his reply with --reply",
        )
    if given.page is not None:
        return page_word(act, given.page)
    if given.typed is not None:
        state = places.workspace(folder).state
        return word_typed.typed_word(act, given.typed, state=state, environ=environ)
    if given.reply is not None:
        port = replies or inbox.bound(folder, environ)
        return word_reply.replied_word(act, given.reply, given.put, port)
    raise missing(act)


def heard_words(
    act: Act,
    given: Given,
    *,
    folder: Path,
    environ: Mapping[str, str],
    replies: Replies | None = None,
) -> Heard:
    """The owner's word that `given` proves for `act`, as `heard` checks it, with his own
    words of what the act should do beside it (`Heard.words`): his Repair, whose builder gets
    his words beside any agent's fix (`typed_words`).
    """
    if given.reply is None or given.typed is not None or given.page is not None:
        found = heard(act, given, folder=folder, environ=environ, replies=replies)
        return Heard(word=found, words=typed_words(act, found))
    port = replies or inbox.bound(folder, environ)
    found, sent = word_reply.replied(act, given.reply, given.put, port)
    return Heard(word=found, words=word_reply.words_of(act, sent))


def typed_words(act: Act, found: OwnerWord) -> str | None:
    """His words in the typed word `found`: his whole message, but none for a message that
    holds only the act's pick, such as the one word "repair", which gives no note."""
    if found.source != "typed":
        return None
    pick = act.pick
    if pick is not None and folded(found.message) == folded(pick):
        return None
    return found.message


def missing(act: Act) -> Refusal:
    """The refusal of a call in his name that gives no proof of his word."""
    return Refusal(
        "owner-word-missing",
        f"{act.what} acts in the owner's name and gives no proof of his word: it needs a "
        "sentence he typed or his reply",
        f"give one whole sentence of a message the owner typed in this session after "
        f"{shown(act.since)} with --typed SENTENCE, or the id of his reply on Lem's question "
        f"in the Inbox thread of {act.task} with --reply ID (the one proof of a merge from a "
        "session of no task that Lem did not mark as such when it started); with neither, ask "
        "the owner and wait for his answer",
    )
