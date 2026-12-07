"""The owner's words in a repository since a moment, from each place he writes them, for `lem
corrections said` and the retro that reads it: what he typed in the agent's sessions and his
answers on the agent's question pages (the harness), and his notes on the repository's documents
(Plannotator). The Inbox's threads come through `plannotator_messages.Threads`, and the answers
of Lem's own pages through the task records.

Each reader reads files and programs of this machine and sends nothing anywhere. A place the
owner does not use gives no entries; a place the reader could not read gives no entries and one
line of `problems` that names it, so that the two never look the same.
"""

from typing import Literal, Protocol

from lem.records.base import Frozen, Moment, Slug

# Where the owner wrote: a message he typed in a session, a note on a document, a reply in the
# Inbox, an answer on a question page.
type Channel = Literal["typed", "notes", "inbox", "page"]


class Said(Frozen, frozen=True, kw_only=True):
    """One thing the owner wrote: its channel, its moment, his words (for a page's answer, the
    question, the option he chose and his own words when he typed some; empty for a note that
    holds no words, as a deletion), and where it came from: the session's id, the document by
    its path in the checkout, the Inbox thread by its name, the task of the session or of the
    page. A note also keeps its kind (`COMMENT`, `DELETION`, ...) and the text of the document
    it marks (`quote`), which are never his words."""

    channel: Channel
    at: Moment
    text: str
    session: str | None = None
    document: str | None = None
    thread: str | None = None
    task: Slug | None = None
    kind: str | None = None
    quote: str | None = None


class Heard(Frozen, frozen=True, kw_only=True):
    """What a reader found: the owner's words, and one line for each place it could not read
    whole."""

    entries: tuple[Said, ...] = ()
    problems: tuple[str, ...] = ()


class SessionWords(Protocol):
    """What the owner typed in the agent's sessions of the repository, and his answers on
    question pages that reached them, since `since` (everything with None)."""

    def heard(self, since: Moment | None) -> Heard: ...


class Notes(Protocol):
    """The owner's notes on the documents of the repository since `since` (everything with
    None)."""

    def notes(self, since: Moment | None) -> Heard: ...


def answer_text(
    question: str | None, picked: tuple[str, ...], *words: str | None
) -> str:
    """The text of an answer on a question page or in the Inbox: the question, the options the
    owner chose, then his own words, each on its line when it has one; a choice is no sentence,
    so its question stays beside it."""
    joined = "; ".join(picked)
    chose = f"The owner chose: {joined}" if picked else None
    stripped = (line.strip() for line in (question, chose, *words) if line)
    return "\n".join(filter(None, stripped))
