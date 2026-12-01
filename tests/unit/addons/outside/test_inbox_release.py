"""What the Inbox writes, as Lem 0.4.5 reads it, and what 0.4.5 wrote, as this release reads it
(`AGENTS.md`, "A change of the form of a record"): the card's page (`card.json`) and the Inbox's
record (`inbox.json`), in the forms of `src/lem/app/asking/shape.py`,
`src/lem/addons/inbox/records.py` and `src/lem/addons/inbox/messages.py`, copied from the tag
`v0.4.5`, which cannot change."""

from typing import Literal

import msgspec

from fakes.records import MOMENT
from lem.addons.inbox.messages import Sent
from lem.addons.inbox.records import Entry, Record, Wait
from lem.app.asking.shape import Card, Mode, Option, Prompt
from lem.records.base import Frozen, Moment


class OptionOf045(Frozen, frozen=True, kw_only=True):
    """`Option` as Lem 0.4.5 reads it."""

    id: str
    label: str


class PromptOf045(Frozen, frozen=True, kw_only=True):
    """`Prompt` as Lem 0.4.5 reads it."""

    id: str
    prompt: str
    mode: Mode
    options: tuple[OptionOf045, ...]
    optional: bool = False
    minimum: int = 0
    maximum: int | None = None


class CardOf045(Frozen, frozen=True, kw_only=True):
    """`Card` as Lem 0.4.5 reads it."""

    page: str
    session: str
    prompts: tuple[PromptOf045, ...]


KindOf045 = Literal[
    "breaker",
    "session",
    "stopped",
    "criteria",
    "held",
    "card",
    "after_dropped",
    "blocked",
    "plan",
    "review",
    "merge",
    "merged",
]


class WaitOf045(Frozen, frozen=True, kw_only=True):
    """`Wait` of the Inbox's record as Lem 0.4.5 reads it."""

    key: str
    task: str
    kind: KindOf045
    since: Moment
    asks: bool = False
    session: str | None = None
    tip: str | None = None
    review_digest: str | None = None


class SentOf045(Frozen, frozen=True, kw_only=True):
    """The Inbox's receipt as Lem 0.4.5 reads it."""

    message_id: str
    thread_id: str | None = None
    url: str | None = None


class EntryOf045(Frozen, frozen=True, kw_only=True):
    """`Entry` as Lem 0.4.5 reads it."""

    wait: WaitOf045
    key: str
    sent: SentOf045 | None = None
    woke: tuple[str, ...] = ()


class RecordOf045(Frozen, frozen=True, kw_only=True):
    """The Inbox's record as Lem 0.4.5 reads it."""

    entries: tuple[EntryOf045, ...] = ()


def test_a_cards_page_words_read_in_0_4_5_and_its_old_page_reads_now() -> None:
    card = Card(
        page="p",
        session="s",
        prompts=(
            Prompt(
                id="answer",
                prompt="Which store?",
                mode="single",
                options=(
                    Option(id="r", label="Redis", subtitle="runs", recommended=True),
                ),
                context="Sessions live in memory.",
            ),
        ),
    )
    old = msgspec.json.decode(msgspec.json.encode(card), type=CardOf045)
    assert old.prompts[0].options[0].label == "Redis"
    assert old.prompts[0].prompt == "Which store?"
    written = CardOf045(
        page="p",
        session="s",
        prompts=(
            PromptOf045(
                id="answer",
                prompt="Which store?",
                mode="single",
                options=(OptionOf045(id="r", label="Redis"),),
            ),
        ),
    )
    new = msgspec.json.decode(msgspec.json.encode(written), type=Card)
    assert new.prompts[0].context is None
    assert new.prompts[0].options[0] == Option(id="r", label="Redis")


def test_the_inbox_record_of_a_card_and_a_merge_reads_in_0_4_5() -> None:
    entries = tuple(
        Entry(
            wait=Wait(
                key=f"{kind}:shop", task="shop", kind=kind, since=MOMENT, asks=True
            ),
            key=f"{kind}:shop",
            sent=Sent(message_id="msg_1", thread_id="t1", url="/#thread=t1"),
            woke=("reply",),
            woke_to="second",
        )
        for kind in ("card", "merge")
    )
    written = Record(entries=entries, unreached=("card:shop",))
    old = msgspec.json.decode(msgspec.json.encode(written), type=RecordOf045)
    assert [one.wait.kind for one in old.entries] == ["card", "merge"]
    assert old.entries[0].sent == SentOf045(
        message_id="msg_1", thread_id="t1", url="/#thread=t1"
    )
    assert old.entries[0].woke == ("reply",)
    before = msgspec.json.encode(old)
    new = msgspec.json.decode(before, type=Record)
    assert (new.entries[0].woke_to, new.unreached) == (None, ())
