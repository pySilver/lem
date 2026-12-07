"""A later "go alone" on a task: it clears the stop after the plan that his "go alone, plan only"
set, so the task runs to a pull request, and keeps a stop he asked for at the open or by the word
said again (criteria 1, 2, 4 and 5 of
`docs/plans/2026-12-06-later-go-alone-runs-to-a-pull-request.md`, task 1)."""

import dataclasses
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.records import record
from lem.app.decisions.writing import updated
from lem.app.sessions import acts, log, opening
from lem.app.tasks import alone
from lem.app.tasks.alone_reach import Reach
from lem.board.duties import missed
from lem.model.task import alone_word, build_word
from lem.ports.faults import Unanswered
from lem.ports.terminal import Pane
from lem.records.record import Record
from lem.records.work import Plan
from lem.store import places
from unit.asks import world as asks
from unit.board.duties.world import duty_of
from unit.owner import alone_world
from unit.owner.alone_world import LATER, MORNING, World
from unit.sessions.deaf import deafened

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.terminal import Opening

EXPORT = "export-notes"
# Criterion 2's line, word for word.
CLEARED_LINE = (
    "export-notes goes alone: Lem takes the recommended option of each question for the owner, "
    "and the merge is his. Its stop after the plan, which go alone, plan only set, is gone: it "
    "runs to a pull request."
)
STAYS = 'It still stops after its plan for the owner\'s read: "build it" builds it.'
# The line of the same "go alone" run again after a fault of its wake (review 2, finding 2).
ROUSED_LINE = (
    "export-notes has this word of the owner's or a newer one on record, and its plan waits with "
    "no stop after it: Lem woke its session to build it."
)
# The line of the same "go alone" run again while Lem still cannot wake or open the session.
WAITS_LINE = (
    "export-notes has this word of the owner's or a newer one on record, and its plan waits with "
    "no stop after it."
)
# The sentence a word adds when agterm did not take the open of the task that waits at its plan,
# or gave no list of its sessions, around the terminal's words (the landing's review 3, finding
# 2; `docs/plans/2026-12-07-no-workspace-refusal-says-the-truth.md`, criterion 4).
STRANDED = (
    " Lem could not wake or open a session of export-notes ({said}): the owner's same word "
    "again wakes or opens one."
)
# The sentence when agterm lists no session in the workspace of its sessions: what Lem saw, and
# the step that works (`docs/plans/2026-12-07-no-workspace-refusal-says-the-truth.md`, criteria
# 1 and 3).
CLOSED = (
    " Lem could not wake or open a session of export-notes (no workspace of agterm is known for "
    "export-notes: no session is open in the agterm workspace where the sessions of export-notes "
    "ran, or that workspace is closed, and this did not run in a session of agterm): the owner "
    "runs lem session open export-notes in a session of agterm whose folder is in this "
    "repository, and the task's session then opens in the workspace of that session."
)
TAKEN = "works as go alone"
NOON = LATER + timedelta(hours=2)
# A task record of Lem 0.4.25 after "go alone, plan only": its stop has no `plan_only_word`.
OLD_TASK: dict[str, object] = {
    "slug": EXPORT,
    "ask": "export the notes in order",
    "opened": "2026-12-05T07:00:00Z",
    "status": "building",
    "since": "2026-12-05T07:00:00Z",
    "plan_only": True,
    "mode": "alone",
    "mode_since": "2026-12-05T08:00:00Z",
}
OLD_RECORD: dict[str, object] = {
    "schema": 1,
    "release": "0.4.25",
    "revision": 3,
    "task": OLD_TASK,
    "landing": None,
    "journal": [],
}


@pytest.fixture
def world(tmp_path: Path) -> World:
    """The task export-notes in its interview, with no plan committed yet."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.task(found.checkout, slug=EXPORT)
    return found


def opened_with_plan_only(tmp_path: Path) -> World:
    """The task export-notes, opened with "plan only"."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.task(found.checkout, slug=EXPORT, plan_only=True)
    return found


def plan_committed(world: World) -> None:
    """The lead commits the plan of export-notes."""
    plan = Plan(path="docs/plans/2026-12-06-export-notes.md")
    updated(
        world.checkout / places.STATE,
        EXPORT,
        lambda before: replace(before, task=replace(before.task, plan=plan)),
    )


def waits_at_plan(world: World) -> None:
    """The lead of export-notes commits its plan and stops for the owner's read."""
    plan = Plan(path="docs/plans/2026-12-06-export-notes.md")
    updated(
        world.checkout / places.STATE,
        EXPORT,
        lambda before: replace(
            before,
            task=replace(before.task, plan=plan, status="planned", hold=None),
        ),
    )


def stop(world: World) -> tuple[bool, bool]:
    """The stop after the plan of export-notes on its record: `plan_only`, `plan_only_word`."""
    task = world.read(EXPORT).task
    return task.plan_only, task.plan_only_word


def test_a_later_go_alone_clears_the_stop_his_plan_only_set(world: World) -> None:
    world.said("alone", MORNING, EXPORT, plan_only=True)
    assert world.read(EXPORT).task.plan_only
    later = world.said("alone", LATER, EXPORT)
    assert not world.read(EXPORT).task.plan_only
    assert stop(world) == (False, False)
    assert (later.stop_cleared, later.stop_stays, later.plan_taken) == (
        True,
        False,
        False,
    )
    assert world.read(EXPORT).task.mode == "alone"


def test_the_line_of_the_later_go_alone_says_the_stop_is_gone(world: World) -> None:
    world.said("alone", MORNING, EXPORT, plan_only=True)
    later = world.said("alone", LATER, EXPORT)
    assert alone.line(EXPORT, later) == CLEARED_LINE


def test_a_stop_of_the_open_stays_after_a_later_go_alone(tmp_path: Path) -> None:
    world = opened_with_plan_only(tmp_path)
    went = world.said("alone", MORNING, EXPORT)
    said_line = alone.line(EXPORT, went)
    assert said_line.endswith(f" {STAYS}")
    assert "is gone" not in said_line
    assert stop(world) == (True, False)
    assert (went.stop_stays, went.stop_cleared) == (True, False)


def test_a_stop_of_the_open_stays_after_plan_only_then_go_alone(tmp_path: Path) -> None:
    world = opened_with_plan_only(tmp_path)
    world.said("alone", MORNING, EXPORT, plan_only=True)
    between = world.read(EXPORT).task
    went = world.said("alone", LATER, EXPORT)
    assert alone.line(EXPORT, went).endswith(f" {STAYS}")
    assert (between.plan_only, between.plan_only_word) == (True, False)
    assert stop(world) == (True, False)


def test_plan_only_said_again_on_a_committed_plan_keeps_the_stop(world: World) -> None:
    world.said("alone", MORNING, EXPORT, plan_only=True)
    plan_committed(world)
    again = world.said("alone", LATER, EXPORT, plan_only=True)
    said_line = alone.line(EXPORT, again)
    assert TAKEN not in said_line
    assert said_line.endswith(f" {STAYS}")
    assert stop(world) == (True, True)
    assert (again.plan_taken, again.stop_stays, again.stop_cleared) == (
        False,
        True,
        False,
    )


def test_a_later_go_alone_opens_the_session_of_a_task_that_waits_at_its_plan(
    world: World,
) -> None:
    """The lead stopped at the plan, then its session ended; his later "go alone" opens one,
    since nothing else builds the task (review 1, finding 1)."""
    world.said("alone", MORNING, EXPORT, plan_only=True)
    waits_at_plan(world)
    opening.open_session(world.reach.here, EXPORT, "new", None, MORNING)
    world.terminal.end_agent("session-1")
    went = world.said("alone", LATER, EXPORT).tasks[0]
    assert went.stop_cleared
    assert (went.woke, went.opened) == (False, True)
    newest = log.newest_open(log.read(world.reach.here.folder(EXPORT)))
    assert newest is not None
    assert (newest.session, newest.why, newest.phase) == ("session-2", "owner", "build")


def test_a_later_go_alone_wakes_the_live_session_of_a_task_that_waits_at_its_plan(
    world: World,
) -> None:
    world.said("alone", MORNING, EXPORT, plan_only=True)
    waits_at_plan(world)
    opening.open_session(world.reach.here, EXPORT, "new", None, MORNING)
    went = world.said("alone", LATER, EXPORT).tasks[0]
    assert (went.woke, went.opened) == (True, False)
    assert ("session-1", f"lem: {EXPORT} owner") in world.terminal.told
    assert len(world.terminal.openings) == 1


def ended_at_plan(world: World) -> None:
    """export-notes went alone with "plan only", its lead stopped at the plan, and its session
    ended."""
    world.said("alone", MORNING, EXPORT, plan_only=True)
    waits_at_plan(world)
    opening.open_session(world.reach.here, EXPORT, "new", None, MORNING)
    world.terminal.end_agent("session-1")


def faulted(world: World) -> None:
    """His later "go alone" while agterm gives no list of its sessions: the write clears the
    stop, and the wake after it fails and goes on record as missed."""
    world.terminal.unreadable = "agtermctl gave no answer in its time"
    went = world.said("alone", LATER, EXPORT).tasks[0]
    world.terminal.unreadable = None
    assert (went.stop_cleared, went.woke, went.opened) == (True, False, False)
    assert stop(world) == (False, False)
    assert world.read(EXPORT).task.status == "planned"
    assert misses(world) == [("session-1", "owner")]


def misses(world: World) -> list[tuple[str, str]]:
    """The session and the why of each wake of export-notes that was missed."""
    found = log.read(world.reach.here.folder(EXPORT))
    return [(act.session, act.why) for act in found if isinstance(act, acts.Missed)]


def newest_session(world: World) -> str | None:
    """The newest open session of export-notes on its log."""
    newest = log.newest_open(log.read(world.reach.here.folder(EXPORT)))
    return None if newest is None else newest.session


def test_the_same_go_alone_after_a_fault_of_the_wake_opens_the_session(
    world: World,
) -> None:
    """The landing's review 1, finding 1: the word run again is not newer, writes nothing, and
    still opens the session of the task that waits at its plan with no stop."""
    ended_at_plan(world)
    faulted(world)
    again = world.said("alone", LATER, EXPORT)
    went = again.tasks[0]
    assert (went.changed, went.woke, went.opened) == (False, False, True)
    assert newest_session(world) == "session-2"
    assert alone.line(EXPORT, again) == ROUSED_LINE


def test_a_newer_go_alone_after_a_fault_of_the_wake_opens_the_session(
    world: World,
) -> None:
    ended_at_plan(world)
    faulted(world)
    went = world.said("alone", NOON, EXPORT).tasks[0]
    assert (went.changed, went.stop_cleared, went.opened) == (True, False, True)
    assert newest_session(world) == "session-2"


def test_the_same_go_alone_after_a_fault_wakes_the_lead_that_waits_at_its_plan(
    world: World,
) -> None:
    world.said("alone", MORNING, EXPORT, plan_only=True)
    waits_at_plan(world)
    opening.open_session(world.reach.here, EXPORT, "new", None, MORNING)
    faulted(world)
    went = world.said("alone", LATER, EXPORT).tasks[0]
    assert (went.changed, went.woke, went.opened) == (False, True, False)
    assert ("session-1", f"lem: {EXPORT} owner") in world.terminal.told
    assert len(world.terminal.openings) == 1


def test_a_wake_the_terminal_does_not_take_is_missed_and_the_board_sends_it_again(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The landing's review 2, finding 1: `msg send` to the lead that waits at its plan gets no
    answer; the word ends with its write, the miss is on record, and the board's next tick
    wakes the session."""
    world.said("alone", MORNING, EXPORT, plan_only=True)
    waits_at_plan(world)
    opening.open_session(world.reach.here, EXPORT, "new", None, MORNING)
    deaf = deafened(world.terminal, monkeypatch, "session-1")
    later = world.said("alone", LATER, EXPORT)
    went = later.tasks[0]
    assert (went.stop_cleared, went.woke, went.opened) == (True, False, False)
    assert alone.line(EXPORT, later) == CLEARED_LINE
    assert misses(world) == [("session-1", "owner")]
    assert world.terminal.told == []
    deaf.clear()
    missed.tick(duty_of(world.reach.here, NOON))
    assert world.terminal.told == [("session-1", f"lem: {EXPORT} owner")]


def test_an_open_the_terminal_does_not_take_is_missed_and_the_same_word_opens_it(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    ended_at_plan(world)
    made = world.terminal.open

    def unanswered(made_for: Opening) -> str:
        raise Unanswered(
            "agtermctl", f"the open of {made_for.name} printed no session id"
        )

    monkeypatch.setattr(world.terminal, "open", unanswered)
    went = world.said("alone", LATER, EXPORT).tasks[0]
    assert (went.stop_cleared, went.woke, went.opened) == (True, False, False)
    assert misses(world) == [("session-1", "owner")]
    monkeypatch.setattr(world.terminal, "open", made)
    again = world.said("alone", LATER, EXPORT)
    assert (again.tasks[0].changed, again.tasks[0].opened) == (False, True)
    assert newest_session(world) == "session-2"
    assert alone.line(EXPORT, again) == ROUSED_LINE


def test_the_line_of_a_go_alone_whose_open_the_terminal_does_not_take_says_so(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The landing's review 3, finding 2: the line says that no session took the word, and that
    the same word again opens one, as no duty of the board opens it."""
    ended_at_plan(world)

    def unanswered(made_for: Opening) -> str:
        raise Unanswered(
            "agtermctl", f"the open of {made_for.name} printed no session id"
        )

    monkeypatch.setattr(world.terminal, "open", unanswered)
    later = world.said("alone", LATER, EXPORT)
    went = later.tasks[0]
    assert went.stranded is not None
    assert "printed no session id" in went.stranded
    said = STRANDED.format(said=went.stranded)
    assert alone.line(EXPORT, later) == CLEARED_LINE + said
    again = world.said("alone", LATER, EXPORT)
    assert alone.line(EXPORT, again) == WAITS_LINE + said


def test_a_go_alone_with_no_workspace_to_open_in_ends_with_its_line_and_the_same_word_opens_it(
    world: World,
) -> None:
    """The landing's review 3, finding 1: the lead stopped at its plan, its session ended, and
    the owner closed the workspace of agterm; the open after his "go alone" is refused with
    `no-workspace`, after the write that cleared the stop. The word ends with its line, the miss
    is on record, and once a workspace is back the same word opens the session."""
    ended_at_plan(world)
    panes = dict(world.terminal.panes)
    world.terminal.panes.clear()
    later = world.said("alone", LATER, EXPORT)
    went = later.tasks[0]
    assert (went.stop_cleared, went.woke, went.opened) == (True, False, False)
    assert went.stranded is not None
    assert "no workspace of agterm" in went.stranded
    assert alone.line(EXPORT, later) == CLEARED_LINE + CLOSED
    assert "same word" not in alone.line(EXPORT, later)
    assert stop(world) == (False, False)
    assert misses(world) == [("session-1", "owner")]
    world.terminal.panes.update(panes)
    again = world.said("alone", LATER, EXPORT)
    assert (again.tasks[0].changed, again.tasks[0].opened) == (False, True)
    assert again.tasks[0].stranded is None
    assert newest_session(world) == "session-2"
    assert alone.line(EXPORT, again) == ROUSED_LINE


def test_after_a_closed_workspace_the_open_in_another_workspace_builds_the_task(
    world: World,
) -> None:
    """Criterion 3: the owner's "go alone" ends with the step that works, the same word again
    fails the same way, and `lem session open` in a session of another workspace of agterm
    opens the task's session there, for its build."""
    ended_at_plan(world)
    world.terminal.panes.clear()
    world.said("alone", LATER, EXPORT)
    again = world.said("alone", LATER, EXPORT)
    assert alone.line(EXPORT, again) == WAITS_LINE + CLOSED
    his = Pane(id="S-HIS", name="notes", workspace="W-2")
    world.terminal.panes[his.id] = his
    there = dataclasses.replace(world.reach.here, caller=his.id)
    made = opening.open_session(there, EXPORT, "owner", None, NOON)
    assert (made.workspace, made.phase, made.already) == ("W-2", "build", False)
    assert newest_session(world) == made.session


def test_the_line_of_a_go_alone_with_no_list_of_agterms_sessions_says_the_same_word_again(
    world: World,
) -> None:
    """agterm gave no list of its sessions in its time (`Unlisted`), which may pass: the line
    ends with his same word again, as after a fault of the terminal, and names no command."""
    ended_at_plan(world)
    world.terminal.unreadable = "agtermctl gave no answer in its time"
    later = world.said("alone", LATER, EXPORT)
    assert alone.line(EXPORT, later) == CLEARED_LINE + STRANDED.format(
        said="agterm gave no list of its sessions: agtermctl gave no answer in its time"
    )
    assert "runs this again" not in alone.line(EXPORT, later)


def test_a_wake_of_a_live_session_the_terminal_does_not_take_strands_nothing(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A live session carries the task, so the board's server sends the missed wake again, and
    the line adds no sentence on the session."""
    world.said("alone", MORNING, EXPORT, plan_only=True)
    waits_at_plan(world)
    opening.open_session(world.reach.here, EXPORT, "new", None, MORNING)
    deafened(world.terminal, monkeypatch, "session-1")
    went = world.said("alone", LATER, EXPORT).tasks[0]
    assert went.stranded is None


def test_the_same_go_alone_after_with_me_opens_nothing(world: World) -> None:
    ended_at_plan(world)
    faulted(world)
    world.said("with-me", NOON, EXPORT)
    went = world.said("alone", LATER, EXPORT).tasks[0]
    assert (went.changed, went.woke, went.opened) == (False, False, False)
    assert len(world.terminal.openings) == 1


def test_a_cleared_stop_of_a_task_that_does_not_wait_at_its_plan_opens_no_session(
    world: World,
) -> None:
    world.said("alone", MORNING, EXPORT, plan_only=True)
    went = world.said("alone", LATER, EXPORT).tasks[0]
    assert went.stop_cleared
    assert (went.woke, went.opened) == (False, False)
    assert world.terminal.openings == []


def test_a_later_go_alone_said_in_the_session_that_waits_at_its_plan_opens_none(
    world: World,
) -> None:
    world.said("alone", MORNING, EXPORT, plan_only=True)
    waits_at_plan(world)
    opening.open_session(world.reach.here, EXPORT, "new", None, MORNING)
    inside = Reach(
        here=dataclasses.replace(world.reach.here, caller="session-1"),
        inbox=world.inbox,
    )
    word = alone_word.Word(said=alone_word.ALONE, at=LATER)
    went = alone.said(inside, EXPORT, word).tasks[0]
    assert went.stop_cleared
    assert (went.woke, went.opened) == (False, False)
    assert world.terminal.told == []
    assert len(world.terminal.openings) == 1


def test_plan_only_on_a_committed_plan_with_no_stop_still_works_as_go_alone(
    world: World,
) -> None:
    plan_committed(world)
    went = world.said("alone", MORNING, EXPORT, plan_only=True)
    assert stop(world) == (False, False)
    assert went.plan_taken
    assert TAKEN in alone.line(EXPORT, went)


def test_a_stop_his_word_saved_after_the_read_stays_under_plan_only_on_a_committed_plan() -> (
    None
):
    """The read saw no stop and a committed plan; before the write, his earlier "go alone, plan
    only" saved its stop. The choice is made on the record the write changes."""
    saved = record(
        EXPORT,
        status="building",
        mode="alone",
        mode_since=MORNING,
        plan_only=True,
        plan_only_word=True,
    )
    word = alone_word.Word(
        said=alone_word.ALONE, at=LATER, plan_only=True, plan_committed=True
    )
    after, _ = alone_word.went(saved, word, LATER)
    assert (after.task.plan_only, after.task.plan_only_word) == (True, True)
    told = word.stopped(saved.task, after.task)
    assert told == alone_word.Stop(stays=True)


def test_with_me_between_the_two_words_keeps_the_stop_and_go_alone_still_clears_it(
    world: World,
) -> None:
    world.said("alone", MORNING, EXPORT, plan_only=True)
    back = world.said("with-me", LATER, EXPORT)
    assert stop(world) == (True, True)
    assert not back.stop_cleared
    went = world.said("alone", NOON, EXPORT)
    assert stop(world) == (False, False)
    assert alone.line(EXPORT, went) == CLEARED_LINE


def test_build_it_clears_the_stop_and_its_mark() -> None:
    waiting = record(
        EXPORT, status="planned", mode="alone", plan_only=True, plan_only_word=True
    )
    built = build_word.built(waiting, line="the owner builds the plan", now=LATER)
    assert (built.task.plan_only, built.task.plan_only_word) == (False, False)


def test_a_stop_on_a_record_of_lem_0_4_25_stays_after_go_alone_and_keeps_its_keys() -> (
    None
):
    old = msgspec.convert(OLD_RECORD, Record)
    assert (old.task.plan_only, old.task.plan_only_word) == (True, False)
    word = alone_word.Word(said=alone_word.ALONE, at=LATER)
    after, _ = alone_word.went(old, word, LATER)
    assert after.task.plan_only
    assert word.stopped(old.task, after.task) == alone_word.Stop(stays=True)
    written = msgspec.to_builtins(after)
    assert set(OLD_RECORD) <= set(written)
    assert set(OLD_TASK) <= set(written["task"])
    assert written["task"]["plan_only"] is True


def test_a_stop_his_word_set_is_written_in_keys_lem_0_4_25_reads() -> None:
    word = alone_word.Word(said=alone_word.ALONE, at=LATER, plan_only=True)
    after, _ = alone_word.went(record(EXPORT, status="building"), word, LATER)
    written = msgspec.to_builtins(after)
    assert (written["task"]["plan_only"], written["task"]["plan_only_word"]) == (
        True,
        True,
    )
    assert set(OLD_TASK) <= set(written["task"])
