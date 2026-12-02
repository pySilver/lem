"""The board server's cleanup of a landed task (fast-track-checks-read-criteria-file, 2026-12-01:
its cleanup waited 677.5 minutes after the server recorded its merge, for a session that never
heard its wake): the duty takes it from the record with agterm answering nothing, in a thread of
its own and once while it runs, again after a restart; a refusal the owner or the session must
answer stays on the record as a row; a cleanup done already, and the tasks whose cleanup stays
their session's, get none. The cleanup itself is a stand-in here; the journey runs the real one
(`journeys.test_duties`)."""

import threading
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.app.landing import clean_server, merge_step
from lem.app.owner import looking, scope
from lem.app.sessions import acts, log, opening
from lem.board.duties import clean, conflict
from lem.board.duties.memory import Kept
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
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.kernel.envelope import Envelope
    from lem.records.record import Record

LATER = MOMENT + timedelta(minutes=1)


def worktree(here: Here, slug: str = SLUG) -> None:
    """The task's worktree, as git leaves it."""
    folder = here.where.checkout / ".lem" / "worktrees" / slug
    folder.mkdir(parents=True)
    (folder / ".git").write_text("gitdir: elsewhere\n")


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


def cleaned(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The cleanup as a stand-in that records each task it runs for."""
    ran: list[str] = []

    def run(folder: Path, slug: str) -> None:
        ran.append(slug)

    monkeypatch.setattr(clean_server, "run", run)
    return ran


def joined(kept: Kept) -> None:
    """Wait for each cleanup the duty started."""
    for one in kept.cleaning.values():
        one.join()


def test_a_landed_task_is_cleaned_with_agterm_answering_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    terminal = with_caller()
    terminal.unreadable = "agterm did not answer"
    here = here_of(tmp_path, terminal)
    landed(here)
    ran = cleaned(monkeypatch)
    kept = Kept()
    clean.tick(duty_of(here, LATER, kept))
    joined(kept)
    assert ran == [SLUG]
    assert terminal.told == []
    assert f"the server ran `lem land clean {SLUG}`" in capsys.readouterr().err


def test_a_running_cleanup_is_not_started_twice_and_a_restart_takes_it_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    landed(here)
    gate = threading.Event()
    ran: list[str] = []

    def slow(folder: Path, slug: str) -> None:
        ran.append(slug)
        gate.wait(5)

    monkeypatch.setattr(clean_server, "run", slow)
    kept = Kept()
    clean.tick(duty_of(here, LATER, kept))
    clean.tick(duty_of(here, LATER + timedelta(seconds=20), kept))
    gate.set()
    joined(kept)
    assert ran == [SLUG]
    restarted = Kept()
    clean.tick(duty_of(here, LATER + timedelta(minutes=1), restarted))
    joined(restarted)
    assert ran == [SLUG, SLUG]


def test_a_cleanup_done_already_is_not_done_twice(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    found = landed(here)
    done = Cleaned(
        worktree_gone=True,
        branch_gone=True,
        forge_branch_gone=True,
        at=LATER,
        by="session",
    )
    tasks.update(
        here.where.state,
        SLUG,
        lambda one: replace(one, landing=Landing(phase="ended", cleaned=done)),
        found.revision,
    )
    ran = cleaned(monkeypatch)
    kept = Kept()
    clean.tick(duty_of(here, LATER, kept))
    joined(kept)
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
    landed(here, "no-worktree")
    (here.where.checkout / ".lem" / "worktrees" / "no-worktree" / ".git").unlink()
    ran = cleaned(monkeypatch)
    kept = Kept()
    clean.tick(duty_of(here, LATER, kept))
    joined(kept)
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
    kept = Kept()
    clean.tick(duty_of(here, LATER, kept))
    joined(kept)
    assert ran == []


def test_a_dirty_worktree_stays_and_its_refusal_is_the_owners_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    landed(here)
    tries: list[str] = []

    def dirty(folder: Path, slug: str, *_given: object) -> Envelope:
        tries.append(slug)
        raise Refusal(
            "dirty",
            f"the worktree of {slug} has changes or files of its own: nothing was removed",
            f"the owner keeps or removes them, then lem land clean {slug} runs again",
        )

    monkeypatch.setattr(merge_step, "landed", dirty)
    kept = Kept()
    for minutes in (1, 10, 60):
        clean.tick(duty_of(here, MOMENT + timedelta(minutes=minutes), kept))
        joined(kept)
    assert tries == [SLUG]
    landing = tasks.read(here.where.state, SLUG).landing
    assert landing is not None
    assert landing.unclean is not None
    assert landing.unclean.code == "dirty"
    assert (here.where.checkout / ".lem" / "worktrees" / SLUG).exists()
    now = MOMENT + timedelta(hours=1)
    shown = scope.scoped(looking.looked(here, now), None, now)
    (row,) = [one for one in shown.rows if one.kind == "blocked"]
    found = tasks.read(here.where.state, SLUG)
    assert verbs.verb(row, found.task, found.landing) == (
        f"The server did not clean it up: the worktree of {SLUG} has changes or files of "
        "its own: nothing was removed"
    )


def test_a_cleanup_that_failed_otherwise_waits_and_is_tried_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here = here_of(tmp_path)
    landed(here)
    tries: list[str] = []

    def busy(folder: Path, slug: str, *_given: object) -> Envelope:
        tries.append(slug)
        raise Refusal("step-held", "the session's own cleanup holds the step", "wait")

    monkeypatch.setattr(merge_step, "landed", busy)
    kept = Kept()
    for minutes in (1, 2, 7):
        clean.tick(duty_of(here, MOMENT + timedelta(minutes=minutes), kept))
        joined(kept)
    assert tries == [SLUG, SLUG]
    landing = tasks.read(here.where.state, SLUG).landing
    assert landing is not None
    assert landing.unclean is None


def test_after_the_servers_cleanup_only_a_live_session_gets_the_merged_wake(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    tasks.create(here.where.state, record(SLUG, status="open", since=MOMENT))
    tasks.create(here.where.state, record("gone", status="landed", since=MOMENT))
    opening.open_session(here, SLUG, "new", None, MOMENT)
    done = Cleaned(
        worktree_gone=True,
        branch_gone=True,
        forge_branch_gone=True,
        at=LATER,
        by="server",
    )
    for slug in (SLUG, "gone"):
        current = tasks.read(here.where.state, slug)
        tasks.update(
            here.where.state,
            slug,
            lambda one: replace(
                one,
                task=replace(one.task, status="landed"),
                landing=Landing(phase="ended", cleaned=done),
            ),
            current.revision,
        )
    conflict.tick(duty_of(here, LATER, Kept()))
    conflict.tick(duty_of(here, LATER + timedelta(minutes=1), Kept()))
    woken = [
        act.why for act in log.read(here.folder(SLUG)) if isinstance(act, acts.Wake)
    ]
    assert woken == ["merged"]
    assert log.read(here.folder("gone")) == ()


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
