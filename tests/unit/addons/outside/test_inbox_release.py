"""What the Inbox's cards write, as Lem 0.4.5 reads it, and what 0.4.5 wrote, as this release
reads it (`AGENTS.md`, "A change of the form of a record"): the answer of a task's question
(`task.json`), the card's page (`card.json`) and the Inbox's record (`inbox.json`), each in the
form of `src/lem/records/questions.py`, `src/lem/app/asking/shape.py` and
`src/lem/addons/inbox/records.py` at v0.4.5."""

from typing import Literal

import msgspec

from fakes.records import MOMENT
from lem.addons.inbox.records import Entry, Record, Wait
from lem.app.asking.shape import Card, Mode, Option, Prompt
from lem.records.base import Frozen, Moment
from lem.records.questions import Answer


class AnswerOf045(Frozen, frozen=True, kw_only=True):
    """`Answer` as Lem 0.4.5 reads it."""

    option: str
    label: str
    note: str | None = None
    source: Literal["board", "session", "card"]
    via: Literal["local", "door"] | None = None
    device: Literal["phone", "computer"] | None = None
    agent: str | None = None
    at: Moment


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


class EntryOf045(Frozen, frozen=True, kw_only=True):
    """`Entry` as Lem 0.4.5 reads it; its other structs did not change."""

    wait: WaitOf045
    key: str


class RecordOf045(Frozen, frozen=True, kw_only=True):
    """The Inbox's record as Lem 0.4.5 reads it."""

    entries: tuple[EntryOf045, ...] = ()


def test_an_answer_from_the_inbox_reads_in_0_4_5_as_the_board_servers() -> None:
    given = Answer(
        option="answered",
        label="Postgres",
        note="one less service",
        source="board",
        inbox=True,
        at=MOMENT,
    )
    old = msgspec.json.decode(msgspec.json.encode(given), type=AnswerOf045)
    assert (old.option, old.label, old.note, old.source) == (
        "answered",
        "Postgres",
        "one less service",
        "board",
    )
    written = AnswerOf045(option="answered", label="Redis", source="board", at=MOMENT)
    new = msgspec.json.decode(msgspec.json.encode(written), type=Answer)
    assert (new.source, new.inbox) == ("board", False)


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
        )
        for kind in ("card", "merge")
    )
    old = msgspec.json.decode(
        msgspec.json.encode(Record(entries=entries)), type=RecordOf045
    )
    assert [one.wait.kind for one in old.entries] == ["card", "merge"]
