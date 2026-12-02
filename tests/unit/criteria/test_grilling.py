"""The grilling of the criteria against the code before the owner's yes: the form of an agent's
answer and what it refuses, the seats and the fallback of the same lab, an agent's end and its
failure, the merge of two lists, the lines every reader shows, the bound of the owner's wait, and
a record of Lem 0.4.8 with no grilling."""

import json
import stat
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.records import record
from lem.app.criteria import (
    grill_brief,
    grill_done,
    grill_fail,
    grill_start,
    grill_wait,
    grilled,
)
from lem.app.landing import pr_grilled
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.criteria import grill_form, grill_lines, grill_rows
from lem.model.criteria import grilling as rules
from lem.model.owner import turns
from lem.records.grilling import Grill, Grilling, Obstacle
from lem.records.record import Record
from unit.criteria import world

if TYPE_CHECKING:
    from lem.records.task import Task

ANSWER = """obstacle: 2
place: src/export/rows.py:88
means: An order with no note writes the word None today, so criterion 2 changes a reader too.

obstacle: 1, load
place: `src/export/rows.py:40-52`
means: The export reads all orders of a month at once, so 40,000 rows sit in memory.

view: A column writer beside write_row, fed by the note of each order.
view: The empty cell comes from the writer, not from the reader.
"""
OTHER = """obstacle: 2
place: src/export/rows.py:91
means: The CSV reader of the billing job takes None as a note.

obstacle: 1
place: src/billing/import.py:12
means: The billing import splits rows on a comma, and a note can hold one.
"""
NONE = "no obstacle\n"
SEATS = """[seats]
experts = ["claude/fable:high", "codex/gpt-6.2-astra:high"]
fallback = "claude/opus:high"
"""


def found(text: str, criteria: int = 2) -> grill_form.Found:
    return grill_form.found_of(text, criteria)


def refused_form(text: str, criteria: int = 2) -> Refusal:
    with pytest.raises(Refusal) as caught:
        found(text, criteria)
    assert caught.value.code == grill_rows.CODE
    return caught.value


def test_an_answer_gives_its_obstacles_and_its_short_view() -> None:
    read = found(ANSWER)
    first, second = read.obstacles
    assert first == Obstacle(
        criteria=(2,),
        place="src/export/rows.py:88",
        means="An order with no note writes the word None today, so criterion 2 changes a reader too.",
    )
    assert second.criteria == (1,)
    assert second.load is True
    assert second.place == "src/export/rows.py:40-52"
    assert read.view == (
        "A column writer beside write_row, fed by the note of each order.",
        "The empty cell comes from the writer, not from the reader.",
    )


def test_no_obstacle_is_an_answer_of_one_line() -> None:
    assert found(NONE) == grill_form.Found()


WRONG = {
    "no criterion": "obstacle:\nplace: a.py:1\nmeans: x\n",
    "a word that is no criterion": "obstacle: the export\nplace: a.py:1\nmeans: x\n",
    "a criterion the grilling has not": "obstacle: 3\nplace: a.py:1\nmeans: x\n",
    "no place": "obstacle: 1\nmeans: x\n",
    "a place with no line": "obstacle: 1\nplace: a.py\nmeans: x\n",
    "two places": "obstacle: 1\nplace: a.py:1\nplace: b.py:2\nmeans: x\n",
    "no means": "obstacle: 1\nplace: a.py:1\n",
    "a means on two lines": "obstacle: 1\nplace: a.py:1\nmeans: the first half\nand the second\n",
    "a means split by a line separator": "obstacle: 1\nplace: a.py:1\nmeans: one\u2028two\n",
    "a place before its obstacle": "place: a.py:1\nobstacle: 1\nmeans: x\n",
    "an empty answer": "",
    "words before the form": "Here is my answer.\nno obstacle\n",
    "obstacles and no obstacle": f"{ANSWER}\nno obstacle\n",
    "six lines of view": "no obstacle\n" + "view: a line\n" * 6,
}


@pytest.mark.parametrize("text", WRONG.values(), ids=WRONG.keys())
def test_an_answer_with_a_part_missing_is_refused(text: str) -> None:
    refused_form(text)


def grill(name: str, *obstacles: Obstacle, **fields: object) -> Grill:
    made = Grill(
        name=name,
        seat=f"claude/{name}:high",
        agent="claude",
        started=world.EARLY,
        ended=world.EARLY,
        obstacles=obstacles,
    )
    return msgspec.structs.replace(made, **fields)


def a_grilling(*grills: Grill, **fields: object) -> Grilling:
    made = Grilling(started=world.EARLY, digest="d", criteria=2, grills=grills)
    return msgspec.structs.replace(made, **fields)


def task_with(found_grilling: Grilling | None, **fields: object) -> Task:
    made = record(world.SLUG, status="shaping").task
    criteria = msgspec.structs.replace(made.criteria, grilling=found_grilling)
    return msgspec.structs.replace(made, criteria=criteria, **fields)


def test_two_lists_go_together_and_an_obstacle_both_name_is_marked_so() -> None:
    first, second = found(ANSWER).obstacles
    other_first, other_second = found(OTHER).obstacles
    together = a_grilling(
        grill("fable", first, second), grill("astra", other_first, other_second)
    )
    told = grill_lines.told(task_with(together), None)
    assert told.obstacles == (
        (
            "Criterion 2 (Fable and Astra): An order with no note writes the word None "
            "today, so criterion 2 changes a reader too. (`src/export/rows.py:88`)"
        ),
        (
            "Criterion 1 and the load (Fable): The export reads all orders of a month at "
            "once, so 40,000 rows sit in memory. (`src/export/rows.py:40-52`)"
        ),
        (
            "Criterion 1 (Astra): The billing import splits rows on a comma, and a note "
            "can hold one. (`src/billing/import.py:12`)"
        ),
    )
    assert [one.by for one in told.merged] == [
        ("fable", "astra"),
        ("fable",),
        ("astra",),
    ]
    assert told.grilling is not None
    assert told.grilling.grills[1].obstacles[0].means == (
        "The CSV reader of the billing job takes None as a note."
    )


def test_each_agent_says_what_came_of_its_grilling_and_none_counts_as_no_obstacle() -> (
    None
):
    together = a_grilling(
        grill("fable"),
        grill("astra", ended=None, failed="the agent has no tokens"),
        grill("opus", ended=None, stood_in_for="astra"),
        cut=world.EARLY + timedelta(minutes=8),
    )
    told = grill_lines.told(task_with(together), None)
    assert told.checks == (
        "Fable (claude/fable:high) read the criteria against the code: no obstacle.",
        "Astra (claude/astra:high) failed: the agent has no tokens",
        (
            "Opus (claude/opus:high) did not end within 8 minutes, so its obstacles are "
            "not here."
        ),
    )
    assert told.holds is False


def test_one_agent_alone_and_criteria_that_changed_after_the_grilling_are_said() -> (
    None
):
    alone = a_grilling(grill("fable", view=("A writer beside write_row.",)))
    told = grill_lines.told(task_with(alone), ("other", None))
    assert told.checks[0] == grill_lines.ALONE
    assert told.checks[-1] == grill_lines.BEFORE
    assert told.view == ("Fable's guess: A writer beside write_row.",)
    assert (
        grill_lines.BEFORE not in grill_lines.told(task_with(alone), ("d", None)).checks
    )


def test_a_grilling_holds_his_turn_until_each_agent_ends_or_the_cut() -> None:
    reading = a_grilling(grill("fable"), grill("astra", ended=None))
    waits = task_with(reading, hold=world.WAITS)
    assert rules.holds(waits)
    assert not turns.his_turn(waits)
    cut = msgspec.structs.replace(reading, cut=world.EARLY)
    assert turns.his_turn(task_with(cut, hold=world.WAITS))
    assert turns.his_turn(task_with(None, hold=world.WAITS))


def path_with(folder: Path, *, codex: bool) -> str:
    """A PATH that holds a `codex` program, or none."""
    folder.mkdir(parents=True, exist_ok=True)
    if codex:
        program = folder / "codex"
        program.write_text("#!/bin/sh\n", encoding="utf-8")
        program.chmod(program.stat().st_mode | stat.S_IXUSR)
    return str(folder)


def checkout_of(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, codex: bool, seats: str = SEATS
) -> Path:
    checkout = world.workspace(tmp_path / "repo")
    (checkout / ".lem" / "settings.toml").write_text(seats, encoding="utf-8")
    monkeypatch.setenv("PATH", path_with(tmp_path / "bin", codex=codex))
    world.task(checkout, hold=world.INTERVIEW)
    world.sheet(checkout, world.FULL + world.LOAD)
    return checkout


def test_two_experts_of_two_families_grill_on_one_brief(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    started = grill_start.started(checkout, world.SLUG)
    assert [(one.name, one.seat) for one in started.seats] == [
        ("fable", "claude/fable:high"),
        ("astra", "codex/gpt-6.2-astra:high"),
    ]
    assert started.minutes == 8
    brief = (checkout / started.brief).read_text(encoding="utf-8")
    assert brief.startswith(grill_brief.FOLLOW)
    assert "criteria.md" in brief
    assert "What must never go wrong here (`flow.topics`):\n\n- none is set" in brief
    kept = world.read(checkout).task.criteria.grilling
    assert kept is not None
    assert kept.criteria == 2
    assert kept.load is not None
    assert kept.load.startswith("40,000 orders a month")
    assert [one.name for one in kept.grills] == ["fable", "astra"]


def test_without_codex_the_fallback_of_the_same_lab_stands_in(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=False)
    started = grill_start.started(checkout, world.SLUG)
    assert [(one.name, one.seat, one.stood_in_for) for one in started.seats] == [
        ("fable", "claude/fable:high", None),
        ("opus", "claude/opus:high", "astra"),
    ]


def test_with_no_fallback_one_agent_grills_alone_and_the_page_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seats = SEATS.replace('fallback = "claude/opus:high"', "fallback = false")
    checkout = checkout_of(tmp_path, monkeypatch, codex=False, seats=seats)
    started = grill_start.started(checkout, world.SLUG)
    assert [one.name for one in started.seats] == ["fable"]
    assert grilled.grilled(checkout, world.SLUG).checks[0] == grill_lines.ALONE


def test_an_agent_that_ended_keeps_its_list_and_the_reader_shows_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    grill_start.started(checkout, world.SLUG)
    answer = tmp_path / "fable.md"
    answer.write_text(ANSWER, encoding="utf-8")
    kept = grill_done.ended(checkout, world.SLUG, "fable", str(answer))
    assert len(kept.obstacles) == 2
    assert grilled.grilled(checkout, world.SLUG).holds is True
    (tmp_path / "astra.md").write_text(NONE, encoding="utf-8")
    grill_done.ended(checkout, world.SLUG, "astra", str(tmp_path / "astra.md"))
    told = grilled.grilled(checkout, world.SLUG)
    assert told.holds is False
    assert told.checks == (
        "Fable (claude/fable:high) read the criteria against the code: 2 obstacles.",
        "Astra (codex/gpt-6.2-astra:high) read the criteria against the code: no obstacle.",
    )
    assert len(told.obstacles) == 2
    with pytest.raises(Refusal) as twice:
        grill_done.ended(checkout, world.SLUG, "astra", str(tmp_path / "astra.md"))
    assert twice.value.code == "grill-seat"


def test_a_refused_answer_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    grill_start.started(checkout, world.SLUG)
    answer = tmp_path / "fable.md"
    answer.write_text("obstacle: 7\nplace: a.py:1\nmeans: x\n", encoding="utf-8")
    before = world.read(checkout).revision
    with pytest.raises(Refusal):
        grill_done.ended(checkout, world.SLUG, "fable", str(answer))
    assert world.read(checkout).revision == before


def test_a_failed_agent_gets_the_fallback_once_and_its_line_says_why(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    grill_start.started(checkout, world.SLUG)
    gone = grill_fail.failed(checkout, world.SLUG, "astra", "no tokens\nleft")
    assert gone.failed.failed == "no tokens left"
    assert gone.stand_in is not None
    assert (gone.stand_in.name, gone.stand_in.seat) == ("opus", "claude/opus:high")
    assert gone.stand_in.answer.endswith("grilling/opus.md")
    again = grill_fail.failed(checkout, world.SLUG, "opus", "usage limit")
    assert again.stand_in is None
    told = grilled.grilled(checkout, world.SLUG)
    assert told.checks[1:] == (
        "Astra (codex/gpt-6.2-astra:high) failed: no tokens left",
        "Opus (claude/opus:high) failed: usage limit",
    )


def test_the_wait_ends_at_the_bound_with_the_cut_and_says_who_did_not_end(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    grill_start.started(checkout, world.SLUG)
    (tmp_path / "fable.md").write_text(NONE, encoding="utf-8")
    grill_done.ended(checkout, world.SLUG, "fable", str(tmp_path / "fable.md"))
    began = world.read(checkout).task.criteria.grilling
    assert began is not None
    moments = [began.started + timedelta(minutes=3), began.started + rules.BOUND]
    pauses: list[float] = []
    monkeypatch.setattr(
        clock, "now", lambda: moments.pop(0) if len(moments) > 1 else moments[0]
    )
    told = grill_wait.waited(checkout, world.SLUG, pauses.append)
    assert pauses == [grill_wait.EVERY]
    assert told.holds is False
    assert told.checks[-1] == (
        "Astra (codex/gpt-6.2-astra:high) did not end within 8 minutes, so its "
        "obstacles are not here."
    )
    cut = world.read(checkout).task.criteria.grilling
    assert cut is not None
    assert cut.cut == began.started + rules.BOUND


def test_the_wait_ends_at_once_when_each_agent_ended(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=False)
    grill_start.started(checkout, world.SLUG)
    for name in ("fable", "opus"):
        (tmp_path / f"{name}.md").write_text(NONE, encoding="utf-8")
        grill_done.ended(checkout, world.SLUG, name, str(tmp_path / f"{name}.md"))
    pauses: list[float] = []
    told = grill_wait.waited(checkout, world.SLUG, pauses.append)
    assert pauses == []
    assert told.grilling is not None
    assert told.grilling.cut is None


def test_a_second_start_is_refused_while_the_first_holds_his_page(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    grill_start.started(checkout, world.SLUG)
    with pytest.raises(Refusal) as caught:
        grill_start.started(checkout, world.SLUG)
    assert caught.value.code == "grilling-open"


def test_the_criteria_he_changed_after_the_grilling_say_so_and_start_no_new_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=False)
    grill_start.started(checkout, world.SLUG)
    assert grill_lines.BEFORE not in grilled.grilled(checkout, world.SLUG).checks
    world.sheet(
        checkout, world.FULL.replace("an empty cell", "a blank cell") + world.LOAD
    )
    assert grilled.grilled(checkout, world.SLUG).checks[-1] == grill_lines.BEFORE
    world.sheet(checkout, world.FULL + world.LOAD.replace("40,000", "90,000"))
    assert grilled.grilled(checkout, world.SLUG).checks[-1] == grill_lines.BEFORE


def test_the_pull_request_shows_the_grilling_against_the_approved_criteria() -> None:
    first, _ = found(ANSWER).obstacles
    record = Record(release="0.4.9", task=task_with(a_grilling(grill("fable", first))))
    lines = pr_grilled.grilled(record)
    assert lines[0] == pr_grilled.HEAD
    assert lines[1] == f"  - {grill_lines.ALONE}"
    assert lines[3].startswith(
        "  - obstacle: Criterion 2 (Fable): An order with no note"
    )
    assert pr_grilled.grilled(Record(release="0.4.9", task=task_with(None))) == ()


OLD = Path(__file__).parents[1] / "owner" / "old" / "task-of-lem-0.4.7-skip.json"


def test_a_record_of_the_release_before_reads_with_no_grilling_and_keeps_its_keys(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    old = json.loads(OLD.read_text(encoding="utf-8"))
    old["release"] = "0.4.8"
    read = msgspec.json.decode(json.dumps(old).encode(), type=Record)
    assert read.task.criteria.grilling is None
    assert grill_lines.told(read.task, None) == grill_lines.Told(task="old-skip")
    assert pr_grilled.grilled(read) == ()
    assert turns.interview_turn(read.task, read.task.since) is False
    task = msgspec.structs.replace(
        read.task,
        criteria=msgspec.structs.replace(
            read.task.criteria, grilling=a_grilling(grill("fable"))
        ),
    )
    written = json.loads(msgspec.json.encode(msgspec.structs.replace(read, task=task)))
    assert written["task"]["criteria"]["skip"] == "asked"
    assert set(old["task"]) <= set(written["task"])
    assert set(old["task"]["criteria"]) <= set(written["task"]["criteria"])
    assert "grilling" in written["task"]["criteria"]


PROMPT = Path(__file__).parents[3] / "skills" / "lem" / "prompts" / "grilling.md"


def test_the_example_of_the_grilling_brief_is_an_answer_lem_reads() -> None:
    text = PROMPT.read_text(encoding="utf-8")
    example = [line for line in text.splitlines() if line.startswith("    ")]
    read = found("\n".join(example))
    assert [one.criteria for one in read.obstacles] == [(2,), (1,)]
    assert read.obstacles[1].load is True
    assert len(read.view) == 2
    assert "skills/lem/prompts/grilling.md" in grill_brief.FOLLOW
