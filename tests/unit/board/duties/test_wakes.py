"""The wakes the board server owes a task's session for a conflict, for the end of its landing,
and once after a newer Lem lifted its hold of a release, on the fake terminal."""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.landing import changes
from lem.app.sessions import acts, log
from lem.board.duties import conflict, runner, seams
from lem.kernel import release
from lem.records.holds import Blocked, ReleaseHold
from lem.records.journal.task import StateNoted
from lem.store import tasks
from unit.board.duties.world import duty_of, looked, opened
from unit.landing.owner_repairs import repair, repaired
from unit.owner.looked import TIP, proposed
from unit.sessions.terminal import with_caller
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from lem.app.sessions.here import Here

LATER = MOMENT + timedelta(minutes=5)
HOUR = MOMENT + timedelta(hours=1)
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


def test_after_a_merge_an_open_task_with_no_conflict_waits_as_it_is(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    opened(here, SLUG, proposed=proposed())
    looked(here, SLUG, "MERGEABLE")
    conflict.tick(duty_of(here, HOUR))
    assert wakes(here) == []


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


def test_a_conflict_wake_comes_again_after_his_repair_ended_with_no_commit(
    tmp_path: Path,
) -> None:
    """Criterion 5 of `docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`
    on a conflict: the session was woken for the conflict of the proposed head, and the owner
    answered the merge call of that head with Repair, which refuses the conflict's round while
    it runs; no wake comes while it runs, and once its builder ended with no commit, the
    session is woken for the conflict again, so that the pull request comes onto its base."""
    here = here_of(tmp_path)
    opened(here, SLUG, proposed=proposed())
    looked(here, SLUG, "CONFLICTING")
    conflict.tick(duty_of(here, LATER))
    woken_once = wakes(here)
    assert woken_once[-1] == ("conflict", TIP), woken_once
    asked = MOMENT + timedelta(minutes=10)
    for kept, now in (
        (repair(asked, tip=TIP), MOMENT + timedelta(minutes=20)),
        (repair(asked, tip=TIP, ended=MOMENT + timedelta(minutes=30)), HOUR),
    ):
        current = tasks.read(here.where.state, SLUG)
        tasks.update(
            here.where.state,
            SLUG,
            lambda one, kept=kept: repaired(one, kept),
            current.revision,
        )
        conflict.tick(duty_of(here, now))
    assert wakes(here) == [*woken_once, ("conflict", TIP)]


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
