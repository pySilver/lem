"""The one rule of whether a task goes alone now, read from the task's own word and the owner's
"busy" on the machine (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, "How it works",
its second chart; criteria 6, 7 and 8), and the record forms its words keep: a record of Lem
0.4.23 reads, and what the new code writes keeps each of its keys."""

from datetime import UTC, date, datetime, timedelta

import msgspec
import pytest
from msgspec.structs import replace

from fakes.records import record
from lem.model.owner.alone import Alone, alone
from lem.records.asks import Ask, Question
from lem.records.busy import Busy
from lem.records.task import Shape, Task
from lem.records.tickets import Ticket

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
BUSY = Busy(word="busy", at=EIGHT, machine="macbook")
BACK = Busy(word="back", at=EIGHT + timedelta(hours=4), machine="macbook")
MINE = Shape(type="feat", why="his words", track="full")
THEIRS = replace(MINE, someone_else=True)


def task(**fields: object) -> Task:
    return record("export-notes-in-order", **fields).task


@pytest.mark.parametrize(
    ("fields", "word", "expected"),
    [
        ({}, None, Alone(alone=False)),
        ({}, BACK, Alone(alone=False)),
        ({"shape": MINE}, BUSY, Alone(alone=True, by="busy")),
        ({"shape": THEIRS}, BUSY, Alone(alone=True, by="busy", criteria_his=True)),
        (
            {"ticket": Ticket(tracker="github", id="44")},
            BUSY,
            Alone(alone=True, by="busy", criteria_his=True),
        ),
        (
            {"mode": "alone", "mode_since": EIGHT, "shape": THEIRS, "plan_only": True},
            None,
            Alone(alone=True, by="word", plan_only=True),
        ),
        ({"mode": "alone", "mode_since": EIGHT}, BACK, Alone(alone=True, by="word")),
        (
            {"mode": "alone", "mode_since": EIGHT, "night": date(2026, 12, 5)},
            None,
            Alone(alone=True, by="night"),
        ),
        (
            {"mode": "with-owner", "mode_since": EIGHT + timedelta(hours=2)},
            BUSY,
            Alone(alone=False),
        ),
        (
            {"mode": "with-owner", "mode_since": EIGHT - timedelta(days=1)},
            BUSY,
            Alone(alone=True, by="busy"),
        ),
    ],
    ids=[
        "no word and no busy asks him",
        "back asks him",
        "busy sends his own request alone",
        "busy keeps the criteria of a request somebody else wrote his",
        "busy keeps the criteria of a ticket with no shape yet his",
        "his go alone stands with its stop at the plan and no criteria of his",
        "his go alone stays alone after back",
        "a night's task goes alone",
        "his with me wins over an older busy",
        "a newer busy wins over his with me of yesterday",
    ],
)
def test_whether_a_task_goes_alone_now(
    fields: dict[str, object], word: Busy | None, expected: Alone
) -> None:
    assert alone(task(**fields), word) == expected


OLD_ASK = {
    "id": "q1-20261205T080000Z",
    "kind": "line",
    "path": "ask/q1-20261205T080000Z/question.md",
    "digest": "d",
    "title": "The empty cell",
    "thread": "export-notes-in-order",
    "idempotency_key": "lem-export-notes-in-order-q1-20261205T080000Z",
    "asked": "2026-12-05T08:00:00Z",
    "questions": [
        {
            "number": 1,
            "block": "question",
            "prompt": "Keep an empty cell for a missing note?",
            "options": ["Yes", "No"],
            "recommended": "Yes",
            "state": "open",
        }
    ],
}


def test_an_ask_of_lem_0_4_23_reads_and_a_new_one_keeps_each_of_its_keys() -> None:
    old = msgspec.json.decode(msgspec.json.encode(OLD_ASK), type=Ask)
    assert old.held_withdrawal is None
    assert old.questions[0].went_alone is False
    question = replace(old.questions[0], state="withdrawn", went_alone=True)
    written = msgspec.to_builtins(replace(old, questions=(question,)))
    assert set(OLD_ASK) <= set(written)
    assert set(OLD_ASK["questions"][0]) <= set(written["questions"][0])
    assert msgspec.convert(written["questions"][0], Question).went_alone


def test_the_word_of_a_task_is_kept_in_the_keys_lem_0_4_23_reads() -> None:
    said = replace(task(), mode="alone", mode_since=EIGHT, plan_only=True)
    written = msgspec.to_builtins(said)
    assert (written["mode"], written["mode_since"], written["plan_only"]) == (
        "alone",
        "2026-12-05T08:00:00Z",
        True,
    )
