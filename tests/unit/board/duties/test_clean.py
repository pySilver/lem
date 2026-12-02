"""The board server's cleanup of a landed task (fast-track-checks-read-criteria-file, 2026-12-01:
its cleanup waited 677.5 minutes after the server recorded its merge, for a session that never
heard its wake): the duty takes it from the record alone, with agterm answering nothing and with
or without the worktree, one at a time, in a thread of its own, again after a restart; a refusal
that needs a person or the network is on the record as a row and is tried again; a fault waits
the retry from when it failed; the server's log says the stored result; a cleanup done already,
and the tasks whose cleanup stays their session's, get none; the `merged` wake goes once, after
the cleanup, to a live session only; `lem land clean` after it gives the stored result. The
cleanup is a stand-in here; the journeys run the real one (`journeys.test_duties`)."""

import threading
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.app.landing import clean, clean_local, clean_server, merge_step
from lem.app.owner import looking, scope
from lem.app.sessions import acts, log, opening, waking
from lem.board.duties import clean as duty_clean
from lem.board.duties import conflict
from lem.board.duties.memory import RETRY, Kept
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.owner import verbs
from lem.records.holds import Blocked
from lem.records.landing.merge import Cleaned
from lem.records.landing.record import Landing
from lem.records.tickets import Ticket
from lem.store import tasks
from unit.board.duties.world import duty_of
from unit.sessions.terminal import with_caller
from unit.sessions.world import SLUG, here_of

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.kernel.envelope import Envelope
    from lem.records.record import Record

LATER = MOMENT + timedelta(minutes=1)
DONE = Cleaned(
    worktree_gone=True, branch_gone=True, forge_branch_gone=True, at=LATER, by="server"
)
DIRTY = Refusal(
    "dirty",
    f"the worktree of {SLUG} has changes or files of its own: nothing was removed",
    f"the owner keeps or removes them, then lem land clean {SLUG} runs again",
)


def worktree(here: Here, slug: str = SLUG) -> Path:
    """The task's worktree, as git leaves it."""
    folder = here.where.checkout / ".lem" / "worktrees" / slug
    folder.mkdir(parents=True)
    (folder / ".git").write_text("gitdir: elsewhere\n")
    return folder


def landed(
    here: Here, slug: str = SLUG, fields: dict[str, object] | None = None
) -> Record:
    """A task the forge's merge ended at MOMENT, with the task's `fields`, its worktree
    there."""
    found = record(slug, **{"status": "landed", "since": MOMENT, **(fields or {})})
    worktree(here, slug)
    return tasks.create(
        here.where.state, replace(found, landing=Landing(phase="merged"))
    )


def ended(here: Here, slug: str = SLUG, done: Cleaned = DONE) -> None:
    """The task's cleanup on record, its landing ended, its worktree gone."""
    current = tasks.read(here.where.state, slug)
    tasks.update(
        here.where.state,
        slug,
        lambda one: replace(one, landing=Landing(phase="ended", cleaned=done)),
        current.revision,
    )
    folder = here.where.checkout / ".lem" / "worktrees" / slug
    (folder / ".git").unlink(missing_ok=True)


def cleaned(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The cleanup as a stand-in that records each task it runs for."""
    ran: list[str] = []

    def run(folder: Path, slug: str) -> None:
        ran.append(slug)

    monkeypatch.setattr(clean_server, "run", run)
    return ran


def at(monkeypatch: pytest.MonkeyPatch, moment: datetime) -> None:
    """The clock of the cleanup's thread at `moment`."""
    monkeypatch.setattr(clock, "now", lambda: moment)


def ticked(here: Here, kept: Kept, moment: datetime) -> None:
    """One tick of the cleanup duty at `moment`, and the end of the cleanup it started."""
    duty_clean.tick(duty_of(here, moment, kept))
    for one in kept.cleaning.values():
        one.join()


def test_a_landed_task_is_cleaned_with_agterm_answering_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    terminal = with_caller()
    terminal.unreadable = "agterm did not answer"
    here = here_of(tmp_path, terminal)
    landed(here)
    ran = cleaned(monkeypatch)
    ticked(here, Kept(), LATER)
    assert ran == [SLUG]
    assert terminal.told == []


def test_a_cleanup_cut_off_after_its_worktree_went_ends_after_a_restart(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    landed(here)
    ran = cleaned(monkeypatch)
    (here.where.checkout / ".lem" / "worktrees" / SLUG / ".git").unlink()
    ticked(here, Kept(), LATER)
    assert ran == [SLUG]


def test_an_old_merged_task_whose_worktree_is_gone_is_cleaned(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    found = record("old", status="landed", since=MOMENT)
    tasks.create(here.where.state, replace(found, landing=Landing(phase="merged")))
    ran = cleaned(monkeypatch)
    ticked(here, Kept(), LATER)
    assert ran == ["old"]


def test_one_cleanup_runs_at_a_time(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    landed(here, "a-task")
    landed(here, "b-task")
    gate = threading.Event()
    ran: list[str] = []

    def slow(folder: Path, slug: str) -> None:
        ran.append(slug)
        gate.wait(5)
        ended(here, slug)

    monkeypatch.setattr(clean_server, "run", slow)
    kept = Kept()
    duty_clean.tick(duty_of(here, LATER, kept))
    duty_clean.tick(duty_of(here, LATER + timedelta(seconds=20), kept))
    assert ran == ["a-task"]
    gate.set()
    ticked(here, kept, LATER + timedelta(seconds=40))
    ticked(here, kept, LATER + timedelta(seconds=60))
    assert ran == ["a-task", "b-task"]


def test_a_cleanup_done_already_is_not_done_twice(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    landed(here)
    ended(here, done=replace(DONE, by="session"))
    ran = cleaned(monkeypatch)
    ticked(here, Kept(), LATER)
    assert ran == []


@pytest.mark.parametrize(
    "fields",
    [
        {"ticket": Ticket(tracker="linear", id="MBZ-12")},
        {"part_of": "a-feature"},
        {"hold": Blocked(why="a red base", fix="repair it", since=MOMENT)},
        {"status": "dropped"},
        {"status": "answered"},
    ],
)
def test_the_cleanups_that_stay_their_sessions_are_not_taken(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fields: dict[str, object]
) -> None:
    here = here_of(tmp_path)
    landed(here, fields=fields)
    ran = cleaned(monkeypatch)
    ticked(here, Kept(), LATER)
    assert ran == []


def test_a_feature_keeps_its_cleanup_with_its_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    landed(here, fields={"after": ("a-part",)})
    tasks.create(
        here.where.state, record("a-part", status="landed", part_of=SLUG, since=MOMENT)
    )
    ran = cleaned(monkeypatch)
    ticked(here, Kept(), LATER)
    assert ran == []


def test_a_dirty_worktree_is_the_owners_row_and_is_tried_again_until_it_is_clean(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    here = here_of(tmp_path)
    landed(here)
    tries: list[str] = []

    def dirty(folder: Path, slug: str) -> None:
        tries.append(slug)
        raise DIRTY

    def fetched(*_given: object) -> Envelope:
        message = "a refusal of the worktree comes before any fetch"
        raise AssertionError(message)

    monkeypatch.setattr(clean_local, "held", dirty)
    monkeypatch.setattr(merge_step, "landed", fetched)
    kept = Kept()
    for minutes in (1, 2, 7):
        at(monkeypatch, MOMENT + timedelta(minutes=minutes))
        ticked(here, kept, MOMENT + timedelta(minutes=minutes))
    assert tries == [SLUG, SLUG]
    assert capsys.readouterr().err.count("did not go") == 1
    first = tasks.read(here.where.state, SLUG)
    assert first.landing is not None
    assert first.landing.unclean is not None
    assert first.landing.unclean.at == MOMENT + timedelta(minutes=1)
    assert first.revision == 2
    assert (here.where.checkout / ".lem" / "worktrees" / SLUG).exists()
    now = MOMENT + timedelta(minutes=8)
    shown = scope.scoped(looking.looked(here, now), None, now)
    (row,) = [one for one in shown.rows if one.kind == "blocked"]
    assert verbs.verb(row, first.task, first.landing) == (
        f"Its cleanup waits: the worktree of {SLUG} has changes or files of its own: "
        "nothing was removed"
    )
    path = here.where.checkout / ".lem" / "worktrees" / SLUG
    assert first.landing.unclean.fix == (
        f"the owner keeps or removes them, then lem land clean {SLUG} runs again. The "
        f"worktree is {path}. Lem tries the cleanup again by itself in a few minutes; lem "
        f"land clean {SLUG} runs it now."
    )
    ended(here)
    now = MOMENT + timedelta(minutes=20)
    assert scope.scoped(looking.looked(here, now), None, now).rows == ()


def test_a_fault_waits_the_retry_from_when_it_failed_and_its_traceback_is_logged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    here = here_of(tmp_path)
    landed(here)
    tries: list[str] = []
    late = MOMENT + timedelta(minutes=4)

    def broken(folder: Path, slug: str) -> None:
        tries.append(slug)
        at(monkeypatch, late)
        message = "a fault of Lem"
        raise RuntimeError(message)

    monkeypatch.setattr(clean_server, "run", broken)
    kept = Kept()
    ticked(here, kept, MOMENT)
    ticked(here, kept, MOMENT + RETRY + timedelta(seconds=1))
    assert tries == [SLUG]
    ticked(here, kept, late + RETRY)
    assert tries == [SLUG, SLUG]
    assert "the traceback of the fault of clean" in caplog.text


def test_the_servers_log_says_the_stored_result(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    here = here_of(tmp_path)
    landed(here)
    left = "the branch holds a change made after its push; git branch -D x deletes it"

    def stays(folder: Path, slug: str) -> None:
        ended(here, slug, replace(DONE, branch_gone=False, branch_left=left))

    monkeypatch.setattr(clean_server, "run", stays)
    ticked(here, Kept(), LATER)
    said = capsys.readouterr().err
    assert f"the branch stays ({left})" in said
    assert "the branch went" not in said


def test_no_wake_while_the_servers_cleanup_is_due_and_one_after_it_to_a_live_session(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    tasks.create(here.where.state, record(SLUG, status="open", since=MOMENT))
    opening.open_session(here, SLUG, "new", None, MOMENT)
    current = tasks.read(here.where.state, SLUG)
    tasks.update(
        here.where.state,
        SLUG,
        lambda one: replace(
            one,
            task=replace(one.task, status="landed"),
            landing=Landing(phase="merged"),
        ),
        current.revision,
    )
    worktree(here)
    conflict.tick(duty_of(here, LATER, Kept()))
    assert wakes_of(here) == []
    ended(here)
    for minutes in (2, 3):
        conflict.tick(duty_of(here, MOMENT + timedelta(minutes=minutes), Kept()))
    assert wakes_of(here) == ["merged"]


def wakes_of(here: Here, slug: str = SLUG) -> list[str]:
    """The why of each wake of the task's sessions on record."""
    return [
        act.why for act in log.read(here.folder(slug)) if isinstance(act, acts.Wake)
    ]


def test_a_live_session_hears_of_the_merge_at_its_first_refusal_and_after_the_cleanup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path, with_caller())
    tasks.create(here.where.state, record(SLUG, status="open", since=MOMENT))
    opening.open_session(here, SLUG, "new", None, MOMENT)
    current = tasks.read(here.where.state, SLUG)
    tasks.update(
        here.where.state,
        SLUG,
        lambda one: replace(
            one,
            task=replace(one.task, status="landed"),
            landing=Landing(phase="merged"),
        ),
        current.revision,
    )
    worktree(here)
    conflict.tick(duty_of(here, LATER, Kept()))
    assert wakes_of(here) == []
    at(monkeypatch, MOMENT + timedelta(minutes=5))
    clean_server.kept(here.where.checkout, SLUG, DIRTY)
    for minutes in (2, 3, 9):
        conflict.tick(duty_of(here, MOMENT + timedelta(minutes=minutes), Kept()))
    assert wakes_of(here) == ["merged"]
    ended(here, done=replace(DONE, at=MOMENT + timedelta(minutes=10)))
    for minutes in (11, 12):
        conflict.tick(duty_of(here, MOMENT + timedelta(minutes=minutes), Kept()))
    assert wakes_of(here) == ["merged", "merged"]


def test_no_session_opens_while_the_servers_cleanup_is_due(tmp_path: Path) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    landed(here)
    woke = waking.wake(here, SLUG, "merged", None, LATER)
    assert (woke.woke, woke.opened) == (False, False)
    assert terminal.openings == []


def test_no_session_opens_for_a_task_whose_cleanup_ran(tmp_path: Path) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    landed(here)
    conflict.tick(duty_of(here, LATER, Kept()))
    ended(here)
    conflict.tick(duty_of(here, LATER + timedelta(minutes=1), Kept()))
    woke = waking.wake(here, SLUG, "merged", None, LATER)
    assert (woke.woke, woke.opened) == (False, False)
    assert terminal.openings == []
    assert log.read(here.folder(SLUG)) == ()


def test_a_task_on_its_sessions_path_keeps_its_wake(tmp_path: Path) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    landed(here, fields={"ticket": Ticket(tracker="linear", id="MBZ-12")})
    conflict.tick(duty_of(here, LATER, Kept()))
    assert len(terminal.openings) == 1


def test_lem_land_clean_after_the_servers_cleanup_gives_the_stored_result(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    landed(here)
    ended(here)
    told = clean.run(here.where.checkout, SLUG)
    assert told.ok
    assert told.outcome is not None
    outcome = msgspec.json.decode(told.outcome)
    assert (outcome["by"], outcome["branch_gone"]) == ("server", True)
    assert told.following is not None
    assert told.following.act == "done"
    assert "the board's server" in (told.following.why or "")


def test_a_cleanup_of_the_release_before_reads_and_the_new_one_keeps_its_keys() -> None:
    before = {
        "worktree_gone": True,
        "branch_gone": True,
        "forge_branch_gone": False,
        "at": "2026-11-25T10:01:00Z",
    }
    old = msgspec.json.decode(msgspec.json.encode(before), type=Cleaned)
    assert old.by is None
    written = msgspec.json.decode(msgspec.json.encode(replace(old, by="server")))
    assert before.keys() <= written.keys()
    assert written["by"] == "server"
    landing = msgspec.json.decode(b'{"phase": "merged"}', type=Landing)
    assert landing.unclean is None
