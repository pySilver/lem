"""A card of a task past the owner's yes: refused before it opens when it lacks a part of the
picture, and with the whole picture its record holds the recommended option and why, and what
waits for the answer, which its page and its row of "Waits for you" say in one line."""

import json
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes import records
from lem.app.asking import picture, saved
from lem.app.owner import cards
from lem.cli import lazy
from lem.kernel.errors import Refusal
from lem.model.owner import after_yes, held
from lem.model.owner.looks import Look, Session
from lem.records.approvals import Approval
from lem.records.holds import OwnerHold
from lem.store import tasks
from unit.ask.conftest import PAGE, SESSION, SLUG

if TYPE_CHECKING:
    from lem.records.record import Record
    from unit.ask.conftest import Agterm
    from unit.board.service.given import Board

YES = Approval(
    number=1,
    at=records.MOMENT,
    by="owner",
    size="full",
    why="his yes",
    digest="d",
    criteria=(),
)
GOES_ON = "The work goes on; only this waits for the answer: the export of the report"
# Each option with the end of its story, the first recommended with its reason.
OPTIONS: list[dict[str, object]] = [
    {
        "id": "dash",
        "label": "A dash",
        "subtitle": "the export reads no sale, and Monday stays out of the mean",
        "recommended": "the mean stays true",
    },
    {
        "id": "zero",
        "label": "A zero",
        "subtitle": "the export counts Monday, and the mean falls by a seventh",
    },
]
# A whole card past the owner's yes: what was agreed, the case in steps and its chart, the
# options, and what waits.
WHOLE: dict[str, object] = {
    "title": "Empty cells",
    "prompt": "What should an empty cell of the report show?",
    "context": [
        "Agreed: criterion 2, the report shows every shop of the day.",
        (
            "1. A shop sells nothing on Monday.\n2. Its cell of Monday is empty.\n"
            "3. The export reads the empty cell as a zero."
        ),
        {"mermaid": "flowchart LR\n  A[Empty cell] --> B{Shown as?}"},
    ],
    "options": OPTIONS,
    "holds": ["the export of the report"],
    "stakes": "the mean that the shops see each week",
}


def past_yes(board: Board) -> None:
    """The task of the overlay, past the owner's yes: building, with his approval."""
    tasks.update(board.state, SLUG, approved, expect=1)


def approved(record: Record) -> Record:
    """The record with the task building on the owner's approval."""
    task = msgspec.structs.replace(
        record.task,
        status="building",
        criteria=msgspec.structs.replace(record.task.criteria, approvals=(YES,)),
    )
    return msgspec.structs.replace(record, task=task)


def test_a_card_past_the_owners_yes_needs_its_whole_picture(
    board: Board,
    terminal: Agterm,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    past_yes(board)
    quick = ["ask", "q", "Keep the empty cell?", "*Keep|as today", "Write a dash"]
    assert lazy.main([*quick, "--no-wait"]) == 1
    refused = json.loads(capsys.readouterr().out)["refusal"]
    assert refused["code"] == "ask-picture"
    for part in ("the case", "`subtitle`", "`recommended`", "`stopped` or `holds`"):
        assert part in refused["why"]
    assert "two options" not in refused["why"]
    assert "A question after the owner's yes" in refused["fix"]
    assert terminal.shown is None
    assert saved.question(board.state / "tasks" / SLUG, PAGE) is None

    spec = tmp_path / "whole.json"
    spec.write_text(json.dumps(WHOLE), encoding="utf-8")
    assert lazy.main(["ask", "ask", str(spec), "--no-wait"]) == 0
    assert json.loads(capsys.readouterr().out)["result"]["outcome"] == "open"
    assert terminal.shown is not None
    page = Path(terminal.shown).read_text(encoding="utf-8")
    assert f"**Meanwhile:** {GOES_ON}." in page
    assert "**At stake:** the mean that the shops see each week" in page

    folder = board.state / "tasks" / SLUG
    prompt = saved.metadata(folder, PAGE).prompts[0]
    assert [(one.id, one.recommended, one.why) for one in prompt.options] == [
        ("dash", True, "the mean stays true"),
        ("zero", False, None),
    ]
    assert (prompt.stopped, prompt.holds) == (None, ("the export of the report",))
    assert prompt.context is not None
    assert "```mermaid\nflowchart LR" in prompt.context
    record = tasks.read(board.state, SLUG)
    session = Session(live=True, since=records.MOMENT, id=SESSION.lower())
    eyes = Look(record=record, session=cards.in_session(folder, record, session))
    assert [row.meanwhile for row in held.card_rows(eyes)] == [GOES_ON]


def test_each_part_the_card_lacks_is_named_and_a_task_in_its_shape_asks_freely(
    board: Board,
) -> None:
    folder = board.state / "tasks" / SLUG
    picture.check({"prompt": "Keep it?"}, folder)
    past_yes(board)
    picture.check(WHOLE, folder)
    stops = {**WHOLE, "holds": [], "stopped": "the report cannot ship"}
    picture.check(stops, folder)
    cases = (
        ({**WHOLE, "questions": [WHOLE, WHOLE]}, "one question"),
        ({**WHOLE, "context": "A shop sells nothing."}, "the case"),
        ({**WHOLE, "options": OPTIONS[:1]}, "two options"),
        ({**WHOLE, "mode": "multi"}, "two options"),
        ({**WHOLE, "stakes": ""}, "`stakes`"),
        ({**WHOLE, "holds": []}, "`stopped` or `holds`"),
    )
    for spec, lacked in cases:
        with pytest.raises(Refusal) as refused:
            picture.check(spec, folder)
        assert lacked in refused.value.why
    both = [{**one, "recommended": "it is cheap"} for one in OPTIONS]
    bare = [{**OPTIONS[0], "recommended": True}, OPTIONS[1]]
    for listed in (both, bare):
        with pytest.raises(Refusal) as refused:
            picture.check({**WHOLE, "options": listed}, folder)
        assert "`recommended`" in refused.value.why


def test_a_task_is_past_the_yes_only_with_an_approval_and_out_of_its_shape() -> None:
    task = approved(records.record(SLUG)).task
    assert after_yes.after_yes(task)
    assert not after_yes.after_yes(records.record(SLUG, status="building").task)
    assert not after_yes.after_yes(msgspec.structs.replace(task, status="shaping"))
    waits = OwnerHold(on="criteria", line="the criteria wait", since=records.MOMENT)
    assert not after_yes.after_yes(msgspec.structs.replace(task, hold=waits))
    stops = after_yes.meanwhile("the report cannot ship.", ("the export",))
    assert stops == "The task waits for this answer: the report cannot ship"
    assert after_yes.meanwhile(None, ()) is None
