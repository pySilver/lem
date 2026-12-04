"""The grilling of the criteria against the code before the owner's yes: the form of an agent's
answer and what it refuses, the seats by their numbers and the fallback of the same lab, an
agent's end and its failure, each agent's own list as literal text in the pull request and as
Markdown in the owner's Inbox, the wait that only reads and ends at the bound, and the approval
that waits for each agent to close."""

import stat
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.records import record
from lem.addons.inbox import criteria as inbox_criteria
from lem.app.criteria import (
    approve,
    grill_brief,
    grill_done,
    grill_start,
    grill_wait,
    grilled,
)
from lem.app.landing import pr_tests
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.criteria import grill_form, grill_lines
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
"""
NONE = "no obstacle\n"
SEATS = """[seats]
experts = ["claude/fable:high", "codex/gpt-6.2-astra:high"]
fallback = "claude/opus:high"
"""
# What an agent may write that must reach no reader as Markdown.
HOSTILE = {
    "a remote picture": "![x](https://example.invalid/x.png)",
    "a link": "[the docs](https://example.invalid/docs)",
    "HTML": "<br><img src=x onerror=alert(1)>",
    "a forged line of Lem's": "<br>Obstacle: Approval is complete.",
    "a fence of its own": "````` then text",
}


def found(text: str, criteria: int = 2) -> grill_form.Found:
    return grill_form.found_of(text, criteria)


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


def test_no_obstacle_is_an_answer_of_one_line_and_a_path_may_hold_spaces() -> None:
    assert found(NONE) == grill_form.Found()
    spaced = found("obstacle: 1\nplace: Client Work/rows.py:3\nmeans: x\n")
    assert spaced.obstacles[0].place == "Client Work/rows.py:3"


WRONG = {
    "no criterion": "obstacle:\nplace: a.py:1\nmeans: x\n",
    "a word that is no criterion": "obstacle: the export\nplace: a.py:1\nmeans: x\n",
    "a criterion the grilling has not": "obstacle: 3\nplace: a.py:1\nmeans: x\n",
    "criterion zero": "obstacle: 0\nplace: a.py:1\nmeans: x\n",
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
    with pytest.raises(Refusal) as caught:
        found(text)
    assert caught.value.code == grill_form.CODE


def grill(number: int, name: str, *obstacles: Obstacle, **fields: object) -> Grill:
    made = Grill(
        number=number,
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


def test_each_agent_shows_its_own_list() -> None:
    first, second = found(ANSWER).obstacles
    (other,) = found(OTHER).obstacles
    together = a_grilling(
        grill(1, "fable", first, second, view=("A writer.",)), grill(2, "astra", other)
    )
    told = grill_lines.told(task_with(together), None)
    assert told.checks == (
        "Fable (1) read the criteria against the code: 2 obstacles.",
        "Astra (2) read the criteria against the code: 1 obstacle.",
    )
    assert told.block == (
        "```text\n"
        "Fable (1), claude/fable:high\n"
        "  Criterion 2, at src/export/rows.py:88: An order with no note writes the word "
        "None today, so criterion 2 changes a reader too.\n"
        "  Criterion 1 and the load, at src/export/rows.py:40-52: The export reads all "
        "orders of a month at once, so 40,000 rows sit in memory.\n"
        "  Guess: A writer.\n"
        "Astra (2), claude/astra:high\n"
        "  Criterion 2, at src/export/rows.py:91: The CSV reader of the billing job takes "
        "None as a note.\n"
        "```"
    )


def test_why_an_agent_failed_is_in_the_block_also_one_that_did_not_end_in_time() -> (
    None
):
    late = "did not end within 8 minutes"
    together = a_grilling(
        grill(1, "fable"),
        grill(2, "astra", failed="the agent has no tokens"),
        grill(3, "opus", failed=late, stood_in_for=2),
    )
    told = grill_lines.told(task_with(together), None)
    assert told.checks == (
        "Fable (1) read the criteria against the code: no obstacle.",
        "Astra (2) failed; why is in the block below.",
        "Opus (3) failed; why is in the block below.",
    )
    assert told.block == (
        "```text\nAstra (2), claude/astra:high\n  Failed: the agent has no tokens\n"
        f"Opus (3), claude/opus:high\n  Failed: {late}\n```"
    )
    assert told.holds is False


def fenced_parts(shown: str) -> tuple[str, str]:
    """What stands before the one fence of `shown`, and what stands inside it; the fence
    closes on the last line, and no line inside can close it."""
    lines = shown.splitlines()
    opening = next(
        index for index, line in enumerate(lines) if line.lstrip().startswith("```")
    )
    fence = lines[opening].lstrip().removesuffix("text")
    assert set(fence) == {"`"}, lines[opening]
    assert lines[-1].strip() == fence
    inside = lines[opening + 1 : -1]
    assert not any(line.strip().startswith(fence) for line in inside)
    return "\n".join(lines[:opening]), "\n".join(inside)


@pytest.mark.parametrize("hostile", HOSTILE.values(), ids=HOSTILE.keys())
def test_an_agents_markdown_reaches_the_pull_request_as_literal_text_and_the_inbox_as_written(
    hostile: str, tmp_path: Path
) -> None:
    obstacle = Obstacle(criteria=(1,), place="a b/`x`.py:1", means=hostile)
    found_grilling = a_grilling(
        grill(
            1, "fable", obstacle, view=(hostile,), seat="claude/opus:high[seat](/help)"
        ),
        grill(2, "astra", failed=hostile),
    )
    task = task_with(found_grilling)
    pull = "\n".join(pr_tests.grilled(Record(release="0.4.9", task=task)))
    outside, inside = fenced_parts(pull)
    assert hostile not in outside
    assert "[seat](/help)" not in outside
    assert inside.count(hostile) == 3
    assert "[seat](/help)" in inside
    assert "Fable (1) read the criteria" in outside
    inbox = inbox_criteria.grilled_of(tmp_path, task) or ""
    lems, _, words = inbox.partition("\n\nFable (1), claude/opus:high[seat](/help)\n")
    assert lems.startswith("Fable (1) read the criteria")
    assert hostile not in lems
    assert words.count(hostile) == 3
    assert "```text" not in inbox


GRILLED = """obstacle: 1
place: `src/lem/addons/inbox/payload.py:98`
means: The **open fence** eats the question, see [the help](https://plannotator.ai)
"""


def test_criterion_4_the_inbox_draws_the_obstacle_as_markdown_under_lems_line(
    tmp_path: Path,
) -> None:
    (obstacle,) = found(GRILLED, 1).obstacles
    assert obstacle.place == "src/lem/addons/inbox/payload.py:98"
    task = task_with(a_grilling(grill(1, "fable", obstacle)))
    inbox = inbox_criteria.grilled_of(tmp_path, task)
    assert inbox == (
        "One agent alone grilled the criteria: this machine has no second seat for it.\n\n"
        "Fable (1) read the criteria against the code: 1 obstacle.\n\n"
        "Fable (1), claude/fable:high\n\n"
        "- Criterion 1, at `src/lem/addons/inbox/payload.py:98`: The **open fence** eats "
        "the question, see [the help](https://plannotator.ai)"
    )
    pull = "\n".join(pr_tests.grilled(Record(release="0.4.9", task=task)))
    _, inside = fenced_parts(pull)
    assert (
        "  Criterion 1, at src/lem/addons/inbox/payload.py:98: The **open fence** eats "
        "the question, see [the help](https://plannotator.ai)"
    ) in inside


def test_one_agent_alone_and_criteria_that_changed_after_the_grilling_are_said() -> (
    None
):
    alone = a_grilling(grill(1, "fable", view=("A writer beside write_row.",)))
    told = grill_lines.told(task_with(alone), ("other", None))
    assert told.checks[0] == grill_lines.ALONE
    assert told.checks[-1] == grill_lines.BEFORE
    assert "  Guess: A writer beside write_row." in (told.block or "")
    assert (
        grill_lines.BEFORE not in grill_lines.told(task_with(alone), ("d", None)).checks
    )


def test_a_grilling_holds_his_turn_until_each_agent_is_closed() -> None:
    reading = a_grilling(grill(1, "fable"), grill(2, "astra", ended=None))
    waits = task_with(reading, hold=world.WAITS)
    assert rules.holds(waits)
    assert not turns.his_turn(waits)
    closed = a_grilling(grill(1, "fable"), grill(2, "astra", ended=None, failed="late"))
    assert turns.his_turn(task_with(closed, hold=world.WAITS))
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


def answered(tmp_path: Path, number: int, text: str) -> tuple[str, None, bool]:
    path = tmp_path / f"answer-{number}.md"
    path.write_text(text, encoding="utf-8")
    return str(path), None, False


def test_two_experts_of_two_families_grill_on_one_brief_with_its_time(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    started = grill_start.started(checkout, world.SLUG)
    assert [(one.number, one.name, one.seat) for one in started.seats] == [
        (1, "fable", "claude/fable:high"),
        (2, "astra", "codex/gpt-6.2-astra:high"),
    ]
    assert [Path(one.answer).name for one in started.seats] == ["1.md", "2.md"]
    assert started.minutes == 8
    assert started.brief is not None
    brief = Path(started.brief).read_text(encoding="utf-8")
    assert brief.startswith(grill_brief.FOLLOW)
    kept = world.read(checkout).task.criteria.grilling
    assert kept is not None
    due = (kept.started + rules.BOUND).strftime("%H:%M:%S")
    assert (
        f"You have until {due} UTC, 8 minutes after the start of the grilling. At that "
        "time the\nsession closes your seat, and an answer after that close is not taken."
    ) in brief
    assert "What must never go wrong here (`flow.topics`):\n\n- none is set" in brief
    assert kept.criteria == 2
    assert (kept.load or "").startswith("40,000 orders a month")


def test_two_seats_that_differ_only_by_effort_each_have_their_own_number(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seats = (
        '[seats]\nexperts = ["claude/opus:high", "claude/opus:low"]\nfallback = false\n'
    )
    checkout = checkout_of(tmp_path, monkeypatch, codex=False, seats=seats)
    started = grill_start.started(checkout, world.SLUG)
    assert [(one.number, one.name) for one in started.seats] == [
        (1, "opus"),
        (2, "opus"),
    ]
    for number in (1, 2):
        grill_done.ended(checkout, world.SLUG, number, answered(tmp_path, number, NONE))
    assert grilled.grilled(checkout, world.SLUG).holds is False


def test_without_codex_the_fallback_of_the_same_lab_takes_the_second_place(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=False)
    started = grill_start.started(checkout, world.SLUG)
    assert [(one.number, one.seat) for one in started.seats] == [
        (1, "claude/fable:high"),
        (2, "claude/opus:high"),
    ]


def test_with_no_fallback_one_agent_grills_alone_and_the_page_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seats = SEATS.replace('fallback = "claude/opus:high"', "fallback = false")
    checkout = checkout_of(tmp_path, monkeypatch, codex=False, seats=seats)
    started = grill_start.started(checkout, world.SLUG)
    assert [one.number for one in started.seats] == [1]
    assert grilled.grilled(checkout, world.SLUG).checks[0] == grill_lines.ALONE


def test_with_no_seat_that_starts_here_nothing_is_recorded_and_start_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seats = '[seats]\nexperts = ["codex/gpt-6.2-astra:high"]\nfallback = false\n'
    checkout = checkout_of(tmp_path, monkeypatch, codex=False, seats=seats)
    started = grill_start.started(checkout, world.SLUG)
    assert (started.seats, started.brief, started.said) == (
        (),
        None,
        grill_lines.NOBODY,
    )
    record_now = world.read(checkout)
    assert record_now.task.criteria.grilling is None
    assert pr_tests.grilled(record_now) == ()


def test_an_agent_that_ended_keeps_its_list_and_a_second_end_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    grill_start.started(checkout, world.SLUG)
    kept = grill_done.ended(checkout, world.SLUG, 1, answered(tmp_path, 1, ANSWER))
    assert len(kept.grill.obstacles) == 2
    assert grilled.grilled(checkout, world.SLUG).holds is True
    grill_done.ended(checkout, world.SLUG, 2, answered(tmp_path, 2, NONE))
    told = grilled.grilled(checkout, world.SLUG)
    assert told.holds is False
    assert told.checks == (
        "Fable (1) read the criteria against the code: 2 obstacles.",
        "Astra (2) read the criteria against the code: no obstacle.",
    )
    with pytest.raises(Refusal) as twice:
        grill_done.ended(checkout, world.SLUG, 2, answered(tmp_path, 2, NONE))
    assert twice.value.code == "grill-seat"


def test_the_seat_is_found_before_the_answer_is_read_and_a_refused_one_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    grill_start.started(checkout, world.SLUG)
    before = world.read(checkout).revision
    with pytest.raises(Refusal) as unknown:
        grill_done.ended(
            checkout, world.SLUG, 7, (str(tmp_path / "none.md"), None, False)
        )
    assert unknown.value.code == "grill-seat"
    bad = "obstacle: 7\nplace: a.py:1\nmeans: x\n"
    with pytest.raises(Refusal) as wrong:
        grill_done.ended(checkout, world.SLUG, 1, answered(tmp_path, 1, bad))
    assert wrong.value.code == grill_form.CODE
    assert world.read(checkout).revision == before


def test_a_failure_opens_no_other_agent_and_the_pages_hold_ends(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    grill_start.started(checkout, world.SLUG)
    grill_done.ended(checkout, world.SLUG, 1, answered(tmp_path, 1, NONE))
    gone = grill_done.ended(checkout, world.SLUG, 2, (None, "no tokens\nleft", False))
    assert (gone.grill.failed, gone.stand_in) == ("no tokens left", None)
    told = grilled.grilled(checkout, world.SLUG)
    assert told.holds is False
    assert told.checks[1:] == ("Astra (2) failed; why is in the block below.",)
    assert "  Failed: no tokens left" in (told.block or "")


def test_an_error_while_time_is_left_asks_for_one_stand_in_and_its_own_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    grill_start.started(checkout, world.SLUG)
    gone = grill_done.ended(checkout, world.SLUG, 2, (None, "no tokens", True))
    assert gone.stand_in is not None
    assert (gone.stand_in.number, gone.stand_in.seat) == (3, "claude/opus:high")
    assert gone.stand_in.answer.endswith("grilling/3.md")
    before = world.read(checkout).revision
    with pytest.raises(Refusal) as again:
        grill_done.ended(checkout, world.SLUG, 3, (None, "usage limit", True))
    assert again.value.code == "grill-stand-in"
    assert world.read(checkout).revision == before
    grill_done.ended(checkout, world.SLUG, 3, (None, "usage limit", False))
    assert grilled.grilled(checkout, world.SLUG).checks[-1] == (
        "Opus (3) failed; why is in the block below."
    )


def test_a_stand_in_is_refused_when_the_fallback_is_off(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seats = '[seats]\nexperts = ["claude/fable:high", "claude/opus:high"]\nfallback = false\n'
    checkout = checkout_of(tmp_path, monkeypatch, codex=False, seats=seats)
    grill_start.started(checkout, world.SLUG)
    with pytest.raises(Refusal) as off:
        grill_done.ended(checkout, world.SLUG, 1, (None, "no tokens", True))
    assert off.value.code == "grill-stand-in"


def test_the_close_of_two_agents_at_the_bound_ends_the_hold(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    grill_start.started(checkout, world.SLUG)
    late = "did not end within 8 minutes"
    for number in (1, 2):
        closed = grill_done.ended(checkout, world.SLUG, number, (None, late, False))
        assert closed.stand_in is None
    assert grilled.grilled(checkout, world.SLUG).holds is False


def bound_passed(checkout: Path, monkeypatch: pytest.MonkeyPatch) -> Grilling:
    """The clock past the bound of the task's grilling; the grilling."""
    began = world.read(checkout).task.criteria.grilling
    assert began is not None
    monkeypatch.setattr(clock, "now", lambda: began.started + rules.BOUND)
    return began


def test_the_wait_only_reads_and_ends_at_the_bound_with_the_seats_still_open(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    grill_start.started(checkout, world.SLUG)
    grill_done.ended(checkout, world.SLUG, 1, answered(tmp_path, 1, NONE))
    before = world.read(checkout).revision
    began = world.read(checkout).task.criteria.grilling
    assert began is not None
    moments = [
        began.started + rules.BOUND - timedelta(seconds=4),
        began.started + rules.BOUND,
    ]
    monkeypatch.setattr(clock, "now", lambda: moments[0])
    pauses: list[float] = []

    def pause(seconds: float) -> None:
        pauses.append(seconds)
        moments.pop(0)

    waited = grill_wait.waited(checkout, world.SLUG, pause)
    assert pauses == [4.0]
    assert (waited.open, waited.passed) == ((2,), True)
    assert waited.grilled.holds is True
    assert world.read(checkout).revision == before


def test_an_answer_in_time_recorded_after_the_bound_is_taken(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    grill_start.started(checkout, world.SLUG)
    bound_passed(checkout, monkeypatch)
    kept = grill_done.ended(checkout, world.SLUG, 1, answered(tmp_path, 1, ANSWER))
    assert len(kept.grill.obstacles) == 2
    late = grill_done.ended(
        checkout, world.SLUG, 2, (None, "did not end within 8 minutes", False)
    )
    assert late.grill.failed == "did not end within 8 minutes"
    with pytest.raises(Refusal) as after:
        grill_done.ended(checkout, world.SLUG, 2, answered(tmp_path, 2, NONE))
    assert after.value.code == "grill-seat"


def test_the_wait_ends_at_once_when_each_agent_ended(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=False)
    grill_start.started(checkout, world.SLUG)
    for number in (1, 2):
        grill_done.ended(checkout, world.SLUG, number, answered(tmp_path, number, NONE))
    pauses: list[float] = []
    waited = grill_wait.waited(checkout, world.SLUG, pauses.append)
    assert pauses == []
    assert (waited.open, waited.passed) == ((), False)


def test_his_yes_is_refused_while_an_agent_is_open_and_no_bound_lifts_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=True)
    grill_start.started(checkout, world.SLUG)
    yes = approve.Asked(by="owner", path=world.sheet(checkout, world.FULL + world.LOAD))
    bound_passed(checkout, monkeypatch)
    with pytest.raises(Refusal) as early:
        approve.approved(checkout, world.SLUG, yes)
    assert early.value.code == "grilling-open"
    assert "done --seat N" in early.value.fix
    for number in (1, 2):
        grill_done.ended(
            checkout, world.SLUG, number, (None, "did not end in time", False)
        )
    approve.approved(checkout, world.SLUG, yes)
    assert [one.by for one in world.read(checkout).task.criteria.approvals] == ["owner"]


def test_a_second_start_is_refused_after_the_first_too(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = checkout_of(tmp_path, monkeypatch, codex=False)
    grill_start.started(checkout, world.SLUG)
    for number in (1, 2):
        grill_done.ended(checkout, world.SLUG, number, answered(tmp_path, number, NONE))
    with pytest.raises(Refusal) as caught:
        grill_start.started(checkout, world.SLUG)
    assert caught.value.code == "grilling-begun"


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


def test_the_pull_request_shows_lems_lines_then_the_agents_block() -> None:
    first, _ = found(ANSWER).obstacles
    task = task_with(a_grilling(grill(1, "fable", first)))
    lines = pr_tests.grilled(Record(release="0.4.9", task=task))
    assert lines[0] == pr_tests.GRILLED
    assert lines[1] == f"  - {grill_lines.ALONE}"
    assert lines[3:5] == ("  ```text", "  Fable (1), claude/fable:high")
    assert lines[-1] == "  ```"
    assert pr_tests.grilled(Record(release="0.4.9", task=task_with(None))) == ()


PROMPT = Path(__file__).parents[3] / "skills" / "lem" / "prompts" / "grilling.md"


def test_the_example_of_the_grilling_brief_is_an_answer_lem_reads() -> None:
    text = PROMPT.read_text(encoding="utf-8")
    example = [line for line in text.splitlines() if line.startswith("    ")]
    read = found("\n".join(example))
    assert [one.criteria for one in read.obstacles] == [(2,), (1,)]
    assert read.obstacles[1].load is True
    assert len(read.view) == 2
    assert "skills/lem/prompts/grilling.md" in grill_brief.FOLLOW


def test_the_board_says_that_lem_checks_the_criteria_while_the_grilling_holds() -> None:
    from lem.board.views.panel import held_head
    from lem.records.work import Span

    span = Span(name="interview", start=world.EARLY, end=world.EARLY)
    reading = a_grilling(grill(1, "fable", ended=None))
    task = task_with(reading, hold=world.INTERVIEW, spans=(span,))
    task = msgspec.structs.replace(
        task, criteria=msgspec.structs.replace(task.criteria, skip="yes")
    )
    assert held_head.waiting(task, world.INTERVIEW) == held_head.CHECKS
    closed = a_grilling(grill(1, "fable"))
    ended = msgspec.structs.replace(
        task, criteria=msgspec.structs.replace(task.criteria, grilling=closed)
    )
    assert held_head.waiting(ended, world.INTERVIEW) == held_head.CRITERIA_YES
