"""The wakes the board server owes a task's session: the end of its landing, a conflict, a
refused merge, and the turn of a queued task, each once, on the fake terminal."""

from dataclasses import replace as replace_world
from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.landing import changes, checks_gate, checks_queue
from lem.app.landing.merged import CLOSED
from lem.app.sessions import acts, log, opening
from lem.app.tasks import shape, start
from lem.board.duties import conflict, queue, runner, seams
from lem.board.duties.memory import RETRY, Kept
from lem.board.views import owed
from lem.board.views.panel.waiting import waits_for
from lem.board.views.world import Seen
from lem.kernel import locks, release
from lem.kernel.errors import Fault, Refusal
from lem.model.criteria import contract
from lem.model.landing import merge_texts
from lem.model.landing.checks_line import Entry
from lem.model.task.read import Queue
from lem.records.holds import Blocked, ReleaseHold
from lem.records.journal.task import StateNoted
from lem.records.landing.propose import Standing
from lem.records.task import Shape
from lem.store import tasks
from lem.store.retention.run import pruned
from unit.board.duties.world import duty_of, landing_of, looked, opened
from unit.board.views import small
from unit.owner.looked import TIP, proposed, refused
from unit.sessions.terminal import CALLER, with_caller
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.board.duties.context import Duty

LATER = MOMENT + timedelta(minutes=5)
HOUR = MOMENT + timedelta(hours=1)
OTHER = "d" * 40
# The board's duty that wakes a task's session after a newer Lem lifted its hold of a release,
# by the path the server runs it from (`runner.DUTIES`).
LIFTED = "lem.board.duties.lifted"
RELEASE_HOLD = Blocked(
    why=(
        "waits for a release of Lem after 0.4.29: the body has 71,732 characters, and "
        "GitHub takes 65,536"
    ),
    fix="a release of Lem after 0.4.29, on the owner's word, lifts the hold",
    since=MOMENT,
)


def wakes(here: Here, slug: str = SLUG) -> list[tuple[str, str | None]]:
    """Each wake and each open of the task on record, with its why and head."""
    found = log.read(here.folder(slug))
    heads: list[tuple[str, str | None]] = [
        (act.why, act.head) for act in found if isinstance(act, acts.Wake)
    ]
    opens: list[tuple[str, str | None]] = [
        (act.why, None) for act in found if isinstance(act, acts.Open)
    ]
    return opens + heads


def worktree(here: Here, slug: str = SLUG) -> None:
    """The task's worktree, as git leaves it."""
    folder = here.where.checkout / ".lem" / "worktrees" / slug
    folder.mkdir(parents=True)
    (folder / ".git").write_text("gitdir: elsewhere\n")


def test_a_merge_wakes_the_tasks_session_once_while_its_worktree_stays(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, status="landed", since=LATER)
    gone = made(here, "no-worktree", status="landed", since=LATER).task.slug
    worktree(here)
    kept = Kept()
    conflict.tick(duty_of(here, HOUR, kept))
    conflict.tick(duty_of(here, HOUR + timedelta(minutes=1), kept))
    assert wakes(here) == [("merged", None)]
    assert wakes(here, gone) == []


@pytest.mark.parametrize(
    ("opened_after", "seconds"), [(True, 0), (True, -1), (False, 0), (False, 1)]
)
def test_an_end_wake_uses_the_order_of_the_end_and_session_open(
    tmp_path: Path, *, opened_after: bool, seconds: int
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, status="open")
    worktree(here)
    stamp = LATER + timedelta(seconds=seconds)
    if not opened_after:
        opening.open_session(here, SLUG, "owner", None, stamp)
    current = tasks.read(here.where.state, SLUG)
    tasks.update(
        here.where.state,
        SLUG,
        lambda one: changes.moved(one, "landed", "the pull request is merged", LATER),
        current.revision,
    )
    if opened_after:
        opening.open_session(here, SLUG, "owner", None, stamp)

    later = LATER + timedelta(days=31)
    pruned(here.where.state, 30, "test", later, dry=False)
    conflict.tick(duty_of(here, later))
    conflict.tick(duty_of(here, later + timedelta(seconds=1)))

    assert wakes(here) == (
        [("owner", None)] if opened_after else [("owner", None), ("merged", None)]
    )


@pytest.mark.parametrize("seconds_before_end", [0, 1])
def test_an_end_wake_counts_when_the_tick_stamp_is_at_or_before_the_end(
    tmp_path: Path, seconds_before_end: int
) -> None:
    here = here_of(tmp_path)
    made(here, status="landed", since=LATER)
    worktree(here)
    tick = LATER - timedelta(seconds=seconds_before_end)

    conflict.tick(duty_of(here, tick))
    conflict.tick(duty_of(here, HOUR))

    assert wakes(here) == [("merged", None)]


def test_a_pruned_forge_close_still_wakes_the_tasks_session(tmp_path: Path) -> None:
    here = here_of(tmp_path)
    found = made(here, status="dropped", since=LATER)
    entry = StateNoted(at=LATER, status="dropped", line=f"{CLOSED}: #44 is closed")
    tasks.update(
        here.where.state,
        SLUG,
        lambda one: replace(one, journal=(entry,)),
        found.revision,
    )
    worktree(here)
    pruned(here.where.state, 30, "test", LATER + timedelta(days=31), dry=False)

    conflict.tick(duty_of(here, LATER + timedelta(days=31)))

    assert wakes(here) == [("merged", None)]


def test_a_task_the_forge_closed_is_woken_and_one_dropped_otherwise_is_not(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    closed = StateNoted(at=LATER, status="dropped", line=f"{CLOSED}: #44 is closed")
    own = StateNoted(at=LATER, status="dropped", line="the owner dropped it")
    for slug, entry in (("closed-task", closed), ("own-drop", own)):
        found = made(here, slug, status="dropped", since=LATER)
        tasks.update(
            here.where.state,
            slug,
            lambda one, e=entry: replace(one, journal=(e,)),
            found.revision,
        )
        worktree(here, slug)
    conflict.tick(duty_of(here, HOUR))
    assert wakes(here, "closed-task") == [("merged", None)]
    assert wakes(here, "own-drop") == []


def test_a_conflict_wakes_the_session_once_for_each_head(tmp_path: Path) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    opened(here, SLUG, proposed=proposed())
    opening.open_session(here, SLUG, "new", None, LATER)
    looked(here, SLUG, "CONFLICTING")
    kept = Kept()
    conflict.tick(duty_of(here, HOUR, kept))
    conflict.tick(duty_of(here, HOUR + timedelta(minutes=1), kept))
    assert wakes(here) == [("new", None), ("conflict", "a" * 40)]
    assert terminal.told == [("session-1", f"lem: {SLUG} conflict")]


def test_a_new_proposal_after_a_conflict_is_woken_again_and_another_head_never(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    found = opened(here, SLUG, proposed=proposed())
    looked(here, SLUG, "CONFLICTING")
    conflict.tick(duty_of(here, LATER))
    newer = replace(proposed(), at=HOUR)
    landing = replace(landing_of(found), proposed=newer)
    tasks.update(here.where.state, SLUG, lambda one: replace(one, landing=landing), 1)
    conflict.tick(duty_of(here, HOUR + timedelta(minutes=1)))
    looked(here, SLUG, "CONFLICTING", head=OTHER)
    conflict.tick(duty_of(here, HOUR + timedelta(minutes=2)))
    woken = [act for act in log.read(here.folder(SLUG)) if isinstance(act, acts.Wake)]
    assert [(one.why, one.head) for one in woken] == [("conflict", "a" * 40)] * 2


def test_after_a_merge_an_open_task_with_no_conflict_waits_as_it_is(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    opened(here, SLUG, proposed=proposed())
    looked(here, SLUG, "MERGEABLE")
    conflict.tick(duty_of(here, HOUR))
    assert wakes(here) == []


def test_a_refused_merge_wakes_the_session_once_and_githubs_own_refusal_never(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    merger = replace(refused("lem", "rule"), by="merger")
    opened(here, "by-merger", proposed=proposed(), refused=merger)
    opened(here, "moved-base", proposed=proposed(), refused=refused("lem", "base"))
    opened(here, "by-github", proposed=proposed(), refused=refused("github", "rule"))
    kept = Kept()
    conflict.tick(duty_of(here, HOUR, kept))
    conflict.tick(duty_of(here, HOUR + timedelta(minutes=1), kept))
    assert [why for why, _ in wakes(here, "by-merger")] == ["refused"]
    assert [why for why, _ in wakes(here, "moved-base")] == ["refused"]
    assert wakes(here, "by-github") == []


def three_ticks(here: Here, tick: Callable[[Duty], None]) -> None:
    """The duty `tick` at HOUR, HOUR+20s and HOUR+40s, as the server runs it."""
    kept = Kept()
    for seconds in (0, 20, 40):
        tick(duty_of(here, HOUR + timedelta(seconds=seconds), kept))


@pytest.mark.parametrize("seconds", [0, 5])
def test_a_refusal_written_after_the_tick_began_is_woken_once(
    tmp_path: Path, seconds: int
) -> None:
    here = here_of(tmp_path, with_caller())
    late = replace(refused("lem", "base"), at=HOUR + timedelta(seconds=seconds))
    opened(here, SLUG, proposed=proposed(), refused=late)
    three_ticks(here, conflict.tick)
    assert [why for why, _ in wakes(here)] == ["refused"]


def test_a_conflict_proposed_after_the_tick_began_is_woken_once(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path, with_caller())
    late = replace(proposed(), at=HOUR + timedelta(seconds=5))
    opened(here, SLUG, proposed=late)
    looked(here, SLUG, "CONFLICTING")
    three_ticks(here, conflict.tick)
    woken = [act for act in log.read(here.folder(SLUG)) if isinstance(act, acts.Wake)]
    assert [(one.why, one.head) for one in woken] == [("conflict", TIP)]


def test_a_task_queued_after_the_tick_began_gets_its_turn_once(tmp_path: Path) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, "first", status="landed", since=LATER)
    late = HOUR + timedelta(seconds=5)
    made(here, status="queued", after=("first",), lead="builder", since=late)
    three_ticks(here, queue.tick)
    assert wakes(here) == [("queue", None)]
    assert len(terminal.openings) == 1


def test_a_refusal_before_the_tick_is_woken_once_and_a_new_one_after_that_wake_again(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path, with_caller())
    found = opened(here, SLUG, proposed=proposed(), refused=refused("lem", "base"))
    kept = Kept()
    conflict.tick(duty_of(here, HOUR, kept))
    conflict.tick(duty_of(here, HOUR + timedelta(seconds=20), kept))
    newer = replace(refused("lem", "base"), at=HOUR + timedelta(seconds=30))
    landing = replace(landing_of(found), refused=newer)
    tasks.update(here.where.state, SLUG, lambda one: replace(one, landing=landing), 1)
    conflict.tick(duty_of(here, HOUR + timedelta(seconds=40), kept))
    conflict.tick(duty_of(here, HOUR + timedelta(seconds=60), kept))
    assert [why for why, _ in wakes(here)] == ["refused", "refused"]


def approved_on_a_moved_base(here: Here, slug: str, at: datetime) -> None:
    """An open task whose owner's merge Lem refused because the base moved, his approval
    standing since `at`."""
    found = opened(here, slug, proposed=proposed(), refused=refused("lem", "base"))
    digest = merge_texts.digest_of(
        merge_texts.reasons_now(found), contract.mark(found.task)
    )
    stands = Standing(tip=TIP, reasons_digest=digest, by_act="board", at=at)
    landing = replace(landing_of(found), standing=stands)
    tasks.update(here.where.state, slug, lambda one: replace(one, landing=landing), 1)


def test_the_refusal_of_an_approval_that_stands_is_the_merge_dutys_to_wake(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    approved_on_a_moved_base(here, "task-a", MOMENT)
    approved_on_a_moved_base(here, "task-d", LATER)
    kept = Kept()
    conflict.tick(duty_of(here, HOUR, kept))
    found = tasks.read(here.where.state, "task-a")
    tasks.update(
        here.where.state,
        "task-a",
        lambda one: replace(one, task=replace(one.task, status="landed")),
        found.revision,
    )
    conflict.tick(duty_of(here, HOUR + timedelta(minutes=1), kept))
    assert wakes(here, "task-a") == []
    assert wakes(here, "task-d") == []


def test_a_conflict_of_an_approval_behind_the_front_is_woken_once_it_holds_the_front(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    approved_on_a_moved_base(here, "task-a", MOMENT)
    approved_on_a_moved_base(here, "task-d", LATER)
    looked(here, "task-d", "CONFLICTING")
    kept = Kept()
    conflict.tick(duty_of(here, HOUR, kept))
    assert wakes(here, "task-d") == []
    found = tasks.read(here.where.state, "task-a")
    tasks.update(
        here.where.state,
        "task-a",
        lambda one: replace(one, task=replace(one.task, status="landed")),
        found.revision,
    )
    conflict.tick(duty_of(here, HOUR + timedelta(minutes=1), kept))
    conflict.tick(duty_of(here, HOUR + timedelta(minutes=2), kept))
    assert wakes(here, "task-d") == [("conflict", None), ("conflict", TIP)]


def test_a_task_an_older_lem_stopped_is_woken_for_its_conflict(tmp_path: Path) -> None:
    here = here_of(tmp_path)
    found = opened(here, SLUG, proposed=proposed())
    hold = ReleaseHold(
        began="0.1.0", running="0.3.0", say="it began two releases back", since=MOMENT
    )
    task = replace(found.task, hold=hold)
    tasks.update(here.where.state, SLUG, lambda one: replace(one, task=task), 1)
    looked(here, SLUG, "CONFLICTING")
    conflict.tick(duty_of(here, HOUR))
    assert wakes(here) == [("conflict", None), ("conflict", TIP)]


def test_a_queued_task_gets_its_turn_once_when_its_tasks_ended(tmp_path: Path) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, "first", status="landed", since=LATER)
    made(here, "second", status="answered", since=LATER)
    made(here, "third", status="building", since=LATER)
    made(here, status="queued", after=("first", "second"), lead="builder")
    made(here, "waits", status="queued", after=("first", "third"), lead="builder")
    kept = Kept()
    queue.tick(duty_of(here, HOUR, kept))
    queue.tick(duty_of(here, HOUR + timedelta(minutes=1), kept))
    assert wakes(here) == [("queue", None)]
    assert wakes(here, "waits") == []
    assert len(terminal.openings) == 1


def test_a_queued_task_whose_session_lives_is_woken_and_a_dropped_one_waits(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, "first", status="landed", since=LATER)
    made(here, "gone", status="dropped", since=LATER)
    made(here, status="building", lead="builder")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    task = replace(
        tasks.read(here.where.state, SLUG).task,
        status="queued",
        after=("first",),
        since=LATER,
    )
    tasks.update(here.where.state, SLUG, lambda one: replace(one, task=task), 1)
    made(here, "behind-gone", status="queued", after=("gone",), lead="builder")
    queue.tick(duty_of(here, HOUR))
    assert terminal.told == [("session-1", f"lem: {SLUG} queue")]
    assert wakes(here, "behind-gone") == []


def test_a_task_queued_again_behind_a_second_task_gets_its_turn_when_that_one_ends(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    made(here, "first", status="landed", since=LATER)
    made(here, status="queued", after=("first",), lead="builder", since=LATER)
    queue.tick(duty_of(here, LATER + timedelta(minutes=1)))
    made(here, "second", status="landed", since=HOUR)
    monkeypatch.setattr(shape.clock, "now", lambda: HOUR)
    shape.shaped(
        here.where.checkout,
        SLUG,
        Shape(type="fix", why="a fix", track="small"),
        Queue(after=("second",)),
    )
    queue.tick(duty_of(here, HOUR + timedelta(minutes=1)))
    assert [why for why, _ in wakes(here)] == ["queue", "queue"]


def test_no_queued_task_opens_while_the_terminal_cannot_say_which_sessions_live(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    terminal.unreadable = "agterm did not answer"
    here = here_of(tmp_path, terminal)
    made(here, "first", status="landed", since=LATER)
    made(here, status="queued", after=("first",), lead="builder")
    duty = duty_of(here, HOUR)
    queue.tick(duty)
    assert wakes(here) == []
    assert duty.kept.problems == {
        "sessions": "the board's look at the task sessions failed: agterm's sessions could "
        "not be read: agterm did not answer"
    }
    terminal.unreadable = None
    queue.tick(duty_of(here, HOUR, duty.kept))
    assert duty.kept.problems == {}
    assert wakes(here) == [("queue", None)]


def test_a_task_begun_two_releases_back_is_woken_for_its_conflict_and_its_merge(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    found = opened(here, SLUG, proposed=proposed())
    path = here.folder(SLUG) / tasks.RECORD
    path.write_bytes(tasks.encode(replace(found, release="0.2.0")))
    looked(here, SLUG, "CONFLICTING")
    conflict.tick(duty_of(here, HOUR))
    assert wakes(here) == [("conflict", None), ("conflict", TIP)]

    worktree(here)
    current = tasks.read(here.where.state, SLUG)
    tasks.update(
        here.where.state,
        SLUG,
        lambda one: changes.moved(one, "landed", "merged on GitHub", HOUR),
        current.revision,
    )
    conflict.tick(duty_of(here, HOUR + timedelta(minutes=1)))
    assert wakes(here) == [("conflict", None), ("conflict", TIP), ("merged", None)]


def test_a_damaged_task_it_does_not_name_leaves_the_queued_turn_and_one_it_names_holds_it(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, "first", status="landed", since=LATER)
    made(here, "unrelated", status="dropped", since=LATER)
    made(here, "broken", status="landed", since=LATER)
    made(here, status="queued", after=("first",), lead="builder")
    made(here, "waits", status="queued", after=("broken",), lead="builder")
    for slug in ("unrelated", "broken"):
        (here.folder(slug) / "task.json").write_text("{")
    queue.tick(duty_of(here, HOUR))
    assert wakes(here) == [("queue", None)]
    assert wakes(here, "waits") == []


DAY = timedelta(days=1)


def home_of(here: Here) -> Path:
    """Lem's home folder of the test, which `here_of` names and does not make."""
    assert here.home is not None
    return here.home


def joined(here: Here, pid: int, since: datetime = HOUR) -> checks_queue.Own:
    """A run of another repository that waits in the load line of the test's home folder, its
    file locked by this process until it leaves."""
    entry = Entry(task="other-task", repo="/elsewhere", since=since.timestamp())
    return checks_queue.joined(home_of(here) / checks_gate.LINE, entry, pid)


def crashed(here: Here, pid: int) -> None:
    """The file of a run whose process ended: in the line, and locked by none."""
    joined(here, pid).stream.close()


def ticked(here: Here, kept: Kept, at: datetime) -> None:
    """One tick of the queue duty at `at`, with its own read of the load line, which takes
    `load.lock` at once, since no case that calls it holds the lock."""
    queue.tick(duty_of(here, at, kept))


def test_a_queued_task_opens_once_only_after_the_run_in_the_load_line_left(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, "first", status="landed", since=LATER)
    made(here, status="queued", after=("first",), lead="builder")
    waiting = joined(here, 101)
    kept = Kept()
    ticked(here, kept, HOUR)
    assert wakes(here) == []
    assert terminal.openings == []
    checks_queue.leave(waiting)
    ticked(here, kept, HOUR + timedelta(seconds=20))
    ticked(here, kept, HOUR + timedelta(seconds=40))
    assert wakes(here) == [("queue", None)]
    assert len(terminal.openings) == 1


def test_a_live_session_of_a_queued_task_is_woken_once_only_after_the_line_emptied(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, "first", status="landed", since=LATER)
    made(here, status="building", lead="builder")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    task = replace(
        tasks.read(here.where.state, SLUG).task,
        status="queued",
        after=("first",),
        since=LATER,
    )
    tasks.update(here.where.state, SLUG, lambda one: replace(one, task=task), 1)
    waiting = joined(here, 102)
    kept = Kept()
    ticked(here, kept, HOUR)
    assert terminal.told == []
    checks_queue.leave(waiting)
    ticked(here, kept, HOUR + timedelta(seconds=20))
    ticked(here, kept, HOUR + timedelta(seconds=40))
    assert terminal.told == [("session-1", f"lem: {SLUG} queue")]


def test_a_queue_open_refusal_stays_visible_until_the_retry_succeeds(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, "first", status="landed", since=LATER)
    made(here, status="queued", after=("first",), lead="builder")
    terminal.panes.clear()
    kept = Kept()
    ticked(here, kept, HOUR)
    key = f"queue-start:{SLUG}"
    assert f"no workspace of agterm is known for {SLUG}" in kept.problems[key]
    assert wakes(here) == []

    terminal.panes[CALLER.id] = CALLER
    ticked(here, kept, HOUR + timedelta(seconds=1))
    assert key in kept.problems
    assert wakes(here) == []
    ticked(here, kept, HOUR + RETRY)
    assert wakes(here) == [("queue", None)]
    assert key not in kept.problems


def queued_line(here: Here, kept: Kept) -> str | None:
    """The panel's wait for the queued task, with the acts and failures of this duty."""
    records = tuple(tasks.read(here.where.state, slug) for slug in ("first", SLUG))
    before = Seen(record=records[0])
    queued = Seen(
        record=records[1], session=small.gone(), acts=log.read(here.folder(SLUG))
    )
    world = replace_world(
        small.world(before, queued), queue_failures=queue.failures(kept.problems)
    )
    line = waits_for(world, queued, owed.of_task(world, SLUG))
    return line.text if line is not None else None


def test_an_autonomous_turn_after_a_drop_waits_for_load_and_shows_a_failed_open(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, "first", status="dropped", since=LATER)
    made(here, status="queued", after=("first",), lead="builder", autonomous=True)
    terminal.panes.clear()
    kept = Kept()
    run = joined(here, 105)
    try:
        ticked(here, kept, HOUR)
        assert wakes(here) == []
        assert kept.problems == {}
        assert (
            queued_line(here, kept)
            == "It starts when no checks or test runs wait on this Mac"
        )
    finally:
        checks_queue.leave(run)

    failed_at = HOUR + timedelta(seconds=20)
    ticked(here, kept, failed_at)
    assert wakes(here) == []
    assert f"no workspace of agterm is known for {SLUG}" in (
        queued_line(here, kept) or ""
    )

    terminal.panes[CALLER.id] = CALLER
    ticked(here, kept, failed_at + RETRY)
    ticked(here, kept, failed_at + 2 * RETRY)
    assert kept.problems == {}
    assert wakes(here) == [("queue", None)]
    assert len(terminal.openings) == 1
    with pytest.raises(Refusal) as refused:
        start.may(here.where.checkout, SLUG)
    assert refused.value.code == "after-dropped-decide"


def test_a_queue_wake_failure_leaves_other_turns_free_and_clears_when_no_turn_is_owed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, "first", status="landed", since=LATER)
    made(here, status="building", lead="builder")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    task = replace(
        tasks.read(here.where.state, SLUG).task,
        status="queued",
        after=("first",),
        since=LATER,
    )
    tasks.update(here.where.state, SLUG, lambda one: replace(one, task=task), 1)
    made(here, "later", status="queued", after=("first",), lead="builder")

    def refused(_session: str, _line: str) -> None:
        raise Fault("agterm could not deliver the start signal")

    monkeypatch.setattr(terminal, "tell", refused)
    kept = Kept()
    ticked(here, kept, HOUR)
    key = f"queue-start:{SLUG}"
    assert "agterm could not deliver the start signal" in kept.problems[key]
    assert wakes(here) == [("new", None)]
    assert wakes(here, "later") == [("queue", None)]

    current = tasks.read(here.where.state, SLUG)
    tasks.update(
        here.where.state,
        SLUG,
        lambda one: replace(one, task=replace(one.task, status="building")),
        current.revision,
    )
    ticked(here, kept, HOUR + timedelta(seconds=1))
    assert key not in kept.problems


def test_a_crashed_runs_file_holds_no_turn_and_a_live_run_a_day_old_still_does(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, "first", status="landed", since=LATER)
    made(here, status="queued", after=("first",), lead="builder")
    crashed(here, 103)
    kept = Kept()
    ticked(here, kept, HOUR)
    assert wakes(here) == [("queue", None)]

    made(here, "later", status="queued", after=("first",), lead="builder")
    waiting = joined(here, 104, since=HOUR - DAY)
    ticked(here, kept, HOUR + timedelta(seconds=20))
    assert wakes(here, "later") == []
    checks_queue.leave(waiting)
    assert list((home_of(here) / checks_gate.LINE).iterdir()) == []


def test_a_read_that_waits_its_bound_for_the_load_lock_gives_no_turn_until_the_lock_goes(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    made(here, "first", status="landed", since=LATER)
    made(here, status="queued", after=("first",), lead="builder")
    crashed(here, 105)
    lock = home_of(here) / checks_gate.LOCK
    kept = Kept()
    # A read that tries `load.lock` once, so that the case does not wait for the bound.
    quick = checks_queue.Patience(bound=0.0, pause=0.0)
    with locks.held(lock):
        queue.tick(duty_of(here, HOUR, kept), quick)
    assert wakes(here) == []
    assert kept.problems == {
        queue.LINE: "the board's read of the load line waited 0 seconds for "
        f"{lock}, so no queued task gets its turn now; the next look reads it again"
    }
    ticked(here, kept, HOUR + timedelta(seconds=20))
    assert wakes(here) == [("queue", None)]
    assert kept.problems == {}


def test_a_feature_queued_after_a_dropped_part_gets_its_turn_once_the_resumed_part_landed(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    made(here, "part-one", status="dropped", part_of=SLUG, since=LATER)
    made(
        here,
        "part-two",
        status="landed",
        part_of=SLUG,
        resumed_from="part-one",
        since=LATER,
    )
    made(here, status="queued", after=("part-one", "part-two"), lead="builder")
    ticked(here, Kept(), HOUR)
    assert wakes(here) == [("queue", None)]
    assert not home_of(here).exists()


def test_a_newer_lem_lifts_the_hold_of_a_release_and_the_session_is_woken_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # criterion 8 of `docs/plans/2026-12-11-owner-refusals-hold-the-task.md`: the landing of
    # gift-note holds for a release after 0.4.29, in the hold's form (the owner's O17a)
    here = here_of(tmp_path, with_caller())
    made(here, status="landing", hold=RELEASE_HOLD)
    state = here.where.state
    # Lem 0.4.29 still runs: the hold stands, and the board wakes nobody
    monkeypatch.setattr(release, "running", lambda: "0.4.29")
    assert tasks.read(state, SLUG).task.hold == RELEASE_HOLD
    seams.failure(LIFTED, duty_of(here, LATER))
    assert wakes(here) == []
    # the owner released 0.4.30, which runs: the hold reads gone, its status kept, with one
    # state entry at the hold's own moment, the same at each read
    monkeypatch.setattr(release, "running", lambda: "0.4.30")
    lifted = tasks.read(state, SLUG)
    assert lifted.task.hold is None
    assert lifted.task.status == "landing"
    entry = lifted.journal[-1]
    assert isinstance(entry, StateNoted)
    assert (entry.at, entry.status, entry.hold) == (MOMENT, "landing", None)
    assert tasks.read(state, SLUG) == lifted
    # the board's server wakes the task's session once, and the next look sends nothing more
    assert LIFTED in runner.DUTIES
    for moment in (LATER, HOUR):
        assert seams.failure(LIFTED, duty_of(here, moment)) is None
    assert wakes(here) == [("lifted", None)]
