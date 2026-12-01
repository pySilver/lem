"""One question of a message in the owner's Inbox, as a read of its thread gives it back."""

from lem.records.base import Frozen


class Picked(Frozen, frozen=True, kw_only=True):
    """The owner's answer to one question, as the Inbox keeps it (`read_thread` with
    `format: "full"`, read 2026-12-01): the labels he picked, his own words in place of a
    choice (`other`), his note, a text question's words, or his skip."""

    selected: tuple[str, ...] = ()
    other: str | None = None
    note: str | None = None
    text: str | None = None
    skipped: bool = False


class Asked(Frozen, frozen=True, kw_only=True):
    """One question of a message, with his answer and the reply that sent it, once he sent
    one."""

    key: str = ""
    answer: Picked | None = None
    sent_reply_id: str | None = None
