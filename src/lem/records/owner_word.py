"""The owner's word that a command in his name carries, as Lem checked it and keeps it: the one
record of his words on every record of an act in his name.

His word is one of two proofs: a sentence of a message he typed in the Claude Code session that
runs the command (`typed`), or his reply in the task's thread of the Inbox that picks an option
of the question Lem sent for the act (`reply`). His yes or his No to the criteria takes a third,
his answer on Lem's page that `lem ask page` kept (`page`); no command writes such a word on a
record, since the criteria's commands keep none. The record keeps the sentence quoted (for a
reply, the option he picked), his whole message, its moment, and where it came from. A typed
word of a session that holds no task is his standing word. Text for the forge shows only the
quote, the channel and the time (`line`); his whole message stays on his machine (`local_line`).

Each record that carries it keeps it in a key with a default beside its old ones, which a record
of the release before reads as None (the two-release rule of AGENTS.md).
"""

from datetime import UTC
from typing import Literal

from lem.records.base import Frozen, Moment

# How a moment of his shows: in UTC, to the minute.
SHOWN = "%Y-%m-%d %H:%M UTC"


class OwnerWord(Frozen, frozen=True, kw_only=True):
    """The owner's word: typed in a session, replied in the Inbox or answered on Lem's page, the
    sentence quoted or the option he picked (`quote`), his whole message, when he gave it,
    whether it is a standing word of a session that holds no task, the Claude Code session he
    typed it in, and the thread and the id of his reply."""

    source: Literal["typed", "reply", "page"]
    quote: str
    message: str
    at: Moment
    standing: bool = False
    session: str | None = None
    thread: str | None = None
    reply: str | None = None

    def when(self) -> str:
        """His moment in UTC to the minute."""
        return shown(self.at)

    def line(self) -> str:
        """One plain line of who gave the word, how and when, with only the quote: the text
        that Lem writes for the forge, which holds no other words of his message."""
        if self.source == "page":
            return f'the owner answered "{self.quote}" on Lem\'s page at {self.when()}'
        if self.source == "reply":
            return f'the owner replied "{self.quote}" in the Inbox at {self.when()}'
        if self.standing:
            return (
                f"the owner's standing word, typed at {self.when()} ahead of this merge: "
                f'"{self.quote}"'
            )
        return f'the owner typed "{self.quote}" at {self.when()}'

    def local_line(self) -> str:
        """One plain line of who gave the word, how and when, with his whole message: the text
        that stays on his machine."""
        message = " ".join(self.message.split())
        if self.source == "page":
            return (
                f'the owner answered "{self.quote}" on Lem\'s page at {self.when()}: '
                f'"{message}"'
            )
        if self.source == "reply":
            return (
                f'the owner replied "{self.quote}" in the Inbox at {self.when()}: '
                f'"{message}"'
            )
        if self.standing:
            return (
                f"the owner's standing word, typed at {self.when()} in a session that "
                f'holds no task: "{message}"'
            )
        return f'the owner typed "{self.quote}" at {self.when()}: "{message}"'


def shown(at: Moment) -> str:
    """A moment as a person reads it, in UTC to the minute."""
    return at.astimezone(UTC).strftime(SHOWN)
