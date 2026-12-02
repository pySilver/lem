"""A card of a task past the owner's yes: refused before it opens when it lacks a part of the
picture, and with the whole picture its record holds the recommended option and why, and what
waits for the answer, which its page and its row of "Waits for you" say in one line."""

import json
import webbrowser
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes import records
from lem.app.asking import form, picture, saved
from lem.app.owner import cards
from lem.cli import lazy
from lem.kernel.errors import Refusal
from lem.model.owner import after_yes, held
from lem.model.owner.looks import Look, Session
from lem.records.approvals import Approval
from lem.records.holds import OwnerHold
from lem.records.record import Record
from lem.store import tasks
from unit.ask.conftest import PAGE, SESSION, SLUG

if TYPE_CHECKING:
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
WAITS = (
    "Only this waits for the answer: the export of the report. The rest of the task does "
    "not wait."
)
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
# A whole card past the owner's yes: what was agreed, the case in steps, its chart, the
# options, what waits, and free words for the page only.
WHOLE: dict[str, object] = {
    "title": "Empty cells",
    "prompt": "What should an empty cell of the report show?",
    "agreed": "criterion 2, the report shows every shop of the day.",
    "case": [
        "A shop sells nothing on Monday.",
        "Its cell of Monday is empty.",
        "The export reads the empty cell as a zero.",
    ],
    "chart": "flowchart LR\n  A[Empty cell] --> B{Shown as?}",
    "context": "The export runs at 06:00.",
    "options": OPTIONS,
    "holds": ["the export of the report"],
    "stakes": "the mean that the shops see each week",
    "undo": "a later no turns the dash back into an empty cell in one commit",
}


def past_yes(board: Board) -> None:
    """The task of the overlay, past the owner's yes: building, with his approval."""
    revision = tasks.read(board.state, SLUG).revision
    tasks.update(board.state, SLUG, approved, expect=revision)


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
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Refused in the overlay and in the browser before anything opens, with the spec form as
    its fix; a demo opens; the whole card opens and keeps what waits."""
    past_yes(board)
    quick = ["ask", "q", "Keep the empty cell?", "*Keep|as today", "Write a dash"]
    assert lazy.main([*quick, "--no-wait"]) == 1
    refused = json.loads(capsys.readouterr().out)["refusal"]
    assert refused["code"] == "ask-picture"
    for part in ("`agreed`", "`case`", "`subtitle`", "`recommended`", "`stopped` and"):
        assert part in refused["why"]
    assert "two options" not in refused["why"]
    assert "A question after the owner's yes" in refused["fix"]
    assert "`lem ask ask SPEC`" in refused["fix"]
    assert '"agreed": "...", "case": ["...", "..."]' in refused["fix"]
    assert terminal.shown is None
    assert saved.question(board.state / "tasks" / SLUG, PAGE) is None
    monkeypatch.setattr(webbrowser, "open", lambda _: pytest.fail("no page opens"))
    assert lazy.main([*quick, "--browser", "--timeout", "1"]) == 1
    assert json.loads(capsys.readouterr().out)["refusal"]["code"] == "ask-picture"

    spec = tmp_path / "whole.json"
    spec.write_text(json.dumps(WHOLE), encoding="utf-8")
    assert lazy.main(["ask", "ask", str(spec), "--no-wait"]) == 0
    assert json.loads(capsys.readouterr().out)["result"]["outcome"] == "open"
    assert terminal.shown is not None
    page = Path(terminal.shown).read_text(encoding="utf-8")
    shown = json.loads(
        page[
            page.index('id="hd-spec">') + 13 : page.index(
                "</script>", page.index('id="hd-spec">')
            )
        ]
    )
    assert "context" not in shown
    assert shown["body"] == [
        "**Agreed:** criterion 2, the report shows every shop of the day.",
        (
            "1. A shop sells nothing on Monday.\n2. Its cell of Monday is empty.\n"
            "3. The export reads the empty cell as a zero."
        ),
        {"mermaid": "flowchart LR\n  A[Empty cell] --> B{Shown as?}"},
        {
            "callout": f"**What waits:** {WAITS}\n\n**At stake:** the mean that the shops "
            "see each week\n\n**If the owner says no later:** a later no turns the dash back "
            "into an empty cell in one commit",
            "tone": "warn",
        },
        "The export runs at 06:00.",
    ]

    folder = board.state / "tasks" / SLUG
    prompt = saved.metadata(folder, PAGE).prompts[0]
    assert [(one.id, one.recommended, one.why) for one in prompt.options] == [
        ("dash", True, "the mean stays true"),
        ("zero", False, None),
    ]
    assert (prompt.stopped, prompt.holds) == (None, ("the export of the report",))
    assert (prompt.agreed, len(prompt.case)) == (WHOLE["agreed"], 3)
    assert prompt.chart == WHOLE["chart"]
    assert prompt.context == "The export runs at 06:00."
    record = tasks.read(board.state, SLUG)
    session = Session(live=True, since=records.MOMENT, id=SESSION.lower())
    eyes = Look(record=record, session=cards.in_session(folder, record, session))
    assert [row.meanwhile for row in held.card_rows(eyes)] == [WAITS]


def test_a_demo_in_a_tasks_session_is_no_card_of_the_task(
    board: Board, terminal: Agterm, capsys: pytest.CaptureFixture[str]
) -> None:
    """A demo has no task: in a task past the owner's yes it opens unchecked, the task keeps
    no card question, and `lem waiting` has no card row."""
    past_yes(board)
    assert lazy.main(["ask", "demo", "pick", "--no-wait"]) == 0
    assert json.loads(capsys.readouterr().out)["result"]["outcome"] == "open"
    assert terminal.shown is not None
    assert tasks.read(board.state, SLUG).task.questions == ()
    assert lazy.main(["waiting"]) == 0
    assert json.loads(capsys.readouterr().out)["result"]["cards"] == []


def test_each_part_the_card_lacks_is_named_and_a_task_in_its_shape_asks_freely(
    board: Board,
) -> None:
    folder = board.state / "tasks" / SLUG
    picture.check({"prompt": "Keep it?"}, folder)
    past_yes(board)
    picture.check(WHOLE, folder)
    stops = {**WHOLE, "holds": [], "stopped": "the report cannot ship"}
    picture.check(stops, folder)
    picture.check({"title": "Empty cells", "questions": [WHOLE]}, folder)
    cases = (
        ({**WHOLE, "questions": [WHOLE, WHOLE]}, "one question, not several"),
        ({**WHOLE, "agreed": " "}, "`agreed`"),
        ({**WHOLE, "case": ["A shop sells nothing."]}, "`case`"),
        (
            {**WHOLE, "case": ["A shop sells\rnothing.", "Its cell is empty."]},
            "one line",
        ),
        ({**WHOLE, "options": OPTIONS[:1]}, "two options"),
        ({**WHOLE, "mode": "multi"}, "two options"),
        ({**WHOLE, "stakes": ""}, "`stakes`"),
        ({**WHOLE, "undo": ""}, "exactly one of `undo`"),
        ({**WHOLE, "irreversible": "it drops a table"}, "exactly one of `undo`"),
        ({**WHOLE, "holds": []}, "exactly one of `stopped` and `holds`"),
        (
            {**WHOLE, "stopped": "it cannot ship"},
            "exactly one of `stopped` and `holds`",
        ),
        ({**WHOLE, "options": [OPTIONS[0], {**OPTIONS[1], "label": "a DASH"}]}, "own"),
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


@pytest.mark.parametrize(
    ("label", "cut"),
    [
        ("Zero — for now", True),
        ("Zero – for now", True),
        ("Zero - for now", True),
        ("Show —", True),
        (" ", True),
        ("Gross \u2212 refunds", False),
    ],
    ids=[
        "an-em-dash-separator",
        "an-en-dash-separator",
        "a-hyphen-separator",
        "a-dash-at-the-end-that-the-written-separator-completes",
        "a-blank-label",
        "a-mathematical-minus-the-inbox-keeps",
    ],
)
def test_a_label_the_inbox_would_not_read_back_whole_is_refused(
    board: Board, label: str, *, cut: bool
) -> None:
    past_yes(board)
    spec = {**WHOLE, "options": [OPTIONS[0], {**OPTIONS[1], "label": label}]}
    folder = board.state / "tasks" / SLUG
    if not cut:
        picture.check(spec, folder)
        return
    with pytest.raises(Refusal) as refused:
        picture.check(spec, folder)
    assert "a label of its own" in refused.value.why


@pytest.mark.parametrize(
    "prompt",
    ["- [ ] Keep Redis?", ":::", "Stakes: which mean?", " "],
    ids=[
        "a-task-marker",
        "the-end-of-a-block",
        "a-line-of-the-block",
        "a-blank-prompt",
    ],
)
def test_a_prompt_that_is_no_plain_question_is_refused(
    board: Board, prompt: str
) -> None:
    past_yes(board)
    with pytest.raises(Refusal) as refused:
        picture.check({**WHOLE, "prompt": prompt}, board.state / "tasks" / SLUG)
    assert "`prompt`, a plain question" in refused.value.why


def test_a_task_is_past_the_yes_only_with_an_approval_and_out_of_its_shape() -> None:
    task = approved(records.record(SLUG)).task
    assert after_yes.after_yes(task)
    assert not after_yes.after_yes(records.record(SLUG, status="building").task)
    assert not after_yes.after_yes(msgspec.structs.replace(task, status="shaping"))
    waits = OwnerHold(on="criteria", line="the criteria wait", since=records.MOMENT)
    assert not after_yes.after_yes(msgspec.structs.replace(task, hold=waits))
    stops = after_yes.meanwhile("the report cannot ship.", ())
    assert stops == "The whole task waits for this answer: the report cannot ship."
    assert after_yes.meanwhile(None, ()) is None


# A task with an open card, as the store and the card code of Lem 0.4.7 wrote it (`v0.4.7`).
OLD_TASK = Path(__file__).parents[1] / "owner" / "old" / "task-of-lem-0.4.7-card.json"


def test_a_card_question_lem_0_4_7_wrote_reads_and_a_new_one_keeps_its_keys(
    board: Board,
) -> None:
    """A card question of Lem 0.4.7 reads with no line; a new one keeps each old key, and the
    line of what waits only when it is asked past the owner's yes."""
    raw = OLD_TASK.read_bytes()
    (old,) = msgspec.json.decode(raw, type=Record).task.questions
    assert (old.topic, old.meanwhile, old.note) == ("card", None, None)
    found = Look(
        record=msgspec.json.decode(raw, type=Record),
        session=Session(live=True, since=records.MOMENT, cards=frozenset({old.id})),
    )
    assert [row.meanwhile for row in held.card_rows(found)] == [None]
    folder = board.state / "tasks" / SLUG
    saved.keep(folder, form.metadata(WHOLE, "p-shape", SESSION), b"<html></html>")
    past_yes(board)
    saved.keep(folder, form.metadata(WHOLE, "p-new", SESSION), b"<html></html>")
    before, new = tasks.read(board.state, SLUG).task.questions
    assert (before.meanwhile, new.meanwhile) == (None, WAITS)
    written = msgspec.to_builtins(new)
    (kept,) = json.loads(raw)["task"]["questions"]
    assert kept.keys() <= written.keys()
