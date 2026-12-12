"""The owner's decisions with no proof of his word (`docs/plans/2026-12-11-owner-word-and-builder-
reach-held-in-code.md`, task 3; criteria 7 to 9), each run with today's words: his decision on
breaker 1 (`lem decisions log --by owner --breaker 1`) ends no stop, his yes to the criteria
(`lem criteria approve --file`) approves nothing, his No (`lem criteria change --typed --words`)
and his answer to a question of the task (`lem ask took --typed --question`) are recorded only
when the session holds a turn he typed with those words after Lem asked, and a page's end that a
file names (`lem ask took --page --end`) approves nothing at all."""

from typing import TYPE_CHECKING

from lem.records.decisions import Taken
from lem.records.holds import BreakerHold, OwnerHold
from unit.asks import world
from unit.landing.owner_word import proofs_named
from unit.owner.word_world import (
    AFTER,
    SLUG,
    WHAT,
    criteria_wait,
    interview,
    stopped,
)

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

FULL = """## Acceptance criteria

Size: full, because the export gets a new column and two readers of it.

1. A CSV export holds the gift note of an order: order 1042 with the note "for Ania" has
   that text in its row.
2. An order with no gift note has an empty cell, not the word "None".
"""


def test_criterion_7_his_decision_on_a_breaker_with_no_proof_ends_no_stop(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made = stopped(tmp_path, monkeypatch)
    words = ("--what", WHAT, "--chose", "drop the column", "--why", "his word")
    proofs_named(
        made.run(
            capsys, "decisions", "log", SLUG, "--by", "owner", "--breaker", "1", *words
        )
    )
    task = made.record().task
    assert isinstance(task.hold, BreakerHold)
    assert not [one for one in task.decisions if isinstance(one, Taken)]


def test_criterion_8_his_yes_to_the_criteria_with_no_proof_approves_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=True)
    sheet = world.folder_of(made.checkout) / "criteria.md"
    proofs_named(made.run(capsys, "criteria", "approve", SLUG, "--file", str(sheet)))
    task = made.record().task
    assert task.criteria.approvals == ()
    assert isinstance(task.hold, OwnerHold)


def test_criterion_9_his_no_and_his_answers_need_his_typed_words_or_record_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made = criteria_wait(tmp_path / "no", monkeypatch, asked=True, text=FULL)
    note = "No: an order with no gift note keeps the word None."
    change = ("criteria", "change", SLUG, "--typed", "--words", note)
    made.talk.typed(AFTER, "No: the export keeps the word None.")
    said = made.run(capsys, *change)
    assert (said["code"], said["ok"]) == (1, False), said
    assert made.record().task.criteria.approvals == ()
    assert note not in made.raw()
    made.talk.typed(AFTER, note)
    assert made.run(capsys, *change)["ok"] is True
    assert note in made.raw()

    asked, question = interview(tmp_path / "asked", monkeypatch)
    took = ("ask", "took", SLUG, "--typed", "No", "--question", question)
    said = asked.run(capsys, *took)
    assert (said["code"], said["ok"]) == (1, False), said
    assert asked.record().task.asks[-1].questions[0].answer is None
    asked.talk.typed(AFTER, "No")
    assert asked.run(capsys, *took)["ok"] is True
    answer = asked.record().task.asks[-1].questions[0].answer
    assert answer is not None
    assert answer.words == "No"

    paged = criteria_wait(tmp_path / "page", monkeypatch, asked=True, text=FULL)
    ask = world.ask_of(paged.checkout)
    world.opened(paged.checkout, ask)
    end = tmp_path / "end.json"
    end.write_text('{"decision": "approved"}\n')
    words = ("--ask", ask.id, "--page", "1", "--end", str(end))
    said = paged.run(capsys, "ask", "took", SLUG, *words)
    assert (said["code"], said["ok"]) == (1, False), said
    assert "lem ask page" in said["refusal"]["fix"], said
    assert paged.record().task.criteria.approvals == ()
