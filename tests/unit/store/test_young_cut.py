"""The cut of a young ended task to its permitted files in the hourly prune
(`app/retention/run.py:pruned`, which the board server's duty and `lem prune` call; task 2 of
`docs/plans/2026-12-13-landed-task-keeps-only-what-a-step-reads.md`).

A task that landed, was answered or was dropped, whose cleanup ended and whose folder had no
activity for an hour, keeps only its permitted files, and the run counts what went; a dry run
shows the same cut and removes nothing; a task that has not ended, or whose cleanup is still due,
keeps every file (criterion 7). An entry of its journal, a session act or a file written in its
folder in the last hour keeps every file until an hour after it, and a write between the walk of
the folder and a removal stops the cut at that file (criterion 6). The cut writes nothing into
`task.json`, so the release before reads the same bytes (criterion 8).

The file times are set by the case, and no case waits.
"""

import os
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.app.retention.run import pruned
from lem.app.sessions import acts, log
from lem.records.journal.task import StateNoted
from lem.records.landing.record import Landing
from lem.store import tasks
from lem.store.retention import listing

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime

    from lem.records.landing.record import Phase
    from lem.records.record import Record
    from lem.records.task import Status
    from lem.store.retention.answer import Pruned
    from lem.store.retention.files import Removal

KEEP = 30
SOURCE = ".lem/settings.toml"
# The prune's run at 13:00, three hours after every file of the case was written (MOMENT, 10:00),
# and its run two hours later.
NOW = MOMENT + timedelta(hours=3)
LATER = NOW + timedelta(hours=2)
# Ten minutes before NOW: the session's write of `handoff.md` in the story of criterion 6.
RECENT = NOW - timedelta(minutes=10)
SLUG = "export-notes-in-order"
# The files every ended task keeps, and those no later step reads.
KEPT = ("task.md", "criteria.md", "report.md", "handoff.md", "reviews/review-1.md")
EXPERT = "experts/2026-11-25-101500-which-format/brief.md"
GONE = (
    "checks/r1-1-0b7e4d2c9a61.log",
    "reviews/round-1.log",
    EXPERT,
    "pr-1-4d81dac5b61d.md",
)


def state_of(tmp_path: Path) -> Path:
    """A state folder of this Lem's form, with no task."""
    found = tmp_path / "checkout" / ".lem" / "state"
    found.mkdir(parents=True)
    (found / ".gitignore").write_text("*\n")
    return found


def dated(path: Path, moment: datetime) -> None:
    """Date the file at `path` `moment`."""
    seconds = moment.timestamp()
    os.utime(path, (seconds, seconds), follow_symlinks=False)


def aged(top: Path) -> None:
    """Date `top` and everything in it MOMENT, with no link followed."""
    for at, inner, names in os.walk(top, topdown=False):
        for name in (*inner, *names):
            dated(Path(at) / name, MOMENT)
    dated(top, MOMENT)


def ended(
    state: Path,
    slug: str = SLUG,
    status: Status = "landed",
    phase: Phase = "ended",
    journal: tuple[StateNoted, ...] = (),
) -> Record:
    """Task `slug` with `status` since MOMENT, its landing at `phase`, with the files of KEPT and
    GONE in its folder."""
    made = replace(
        record(slug, status=status, since=MOMENT),
        landing=Landing(phase=phase),
        journal=journal,
    )
    found = tasks.create(state, made)
    folder = state / "tasks" / slug
    for name in (*KEPT, *GONE):
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"{name} of {slug}\n")
    return found


def tree_of(top: Path) -> dict[str, bytes]:
    """Each file under `top` by its path, with its bytes."""
    found: dict[str, bytes] = {}
    for at, _, names in os.walk(top):
        for name in names:
            path = Path(at) / name
            found[path.relative_to(top).as_posix()] = path.read_bytes()
    return found


def cut_of(found: Pruned) -> set[tuple[str, frozenset[str]]]:
    """Each task of a run's cut with the files that went."""
    return {(one.task, frozenset(one.files)) for one in found.cut.tasks}


def test_each_quiet_ended_task_keeps_its_permitted_files_and_a_task_not_ended_every_file(
    tmp_path: Path,
) -> None:
    """Criterion 7: the run cuts each ended task, landed, dropped and answered, that is quiet for
    an hour to its permitted files and counts the tasks, files and bytes that went; the `ready`
    task keeps every file; a dry run shows the same cut and removes nothing; a second run removes
    nothing."""
    state = state_of(tmp_path)
    slugs: dict[str, Status] = {
        "repair-page": "landed",
        "gift-note": "dropped",
        "load-probe": "answered",
    }
    for slug, status in slugs.items():
        ended(state, slug, status)
    ready = "one-order-rule"
    ended(state, ready, "ready", phase="preparing")
    aged(state)
    before = tree_of(state)
    gone = frozenset(GONE)

    dry = pruned(state, KEEP, SOURCE, NOW, dry=True)

    assert tree_of(state) == before
    assert cut_of(dry) == {(slug, gone) for slug in slugs}

    run = pruned(state, KEEP, SOURCE, NOW, dry=False)

    assert cut_of(run) == cut_of(dry)
    for slug in slugs:
        folder = tree_of(state / "tasks" / slug)
        assert sorted(folder) == sorted({"task.json", tasks.LOCK, *KEPT})
    assert tree_of(state / "tasks" / ready) == tree_of_before(before, ready)
    sizes = [len(before[f"tasks/{slug}/{name}"]) for slug in slugs for name in GONE]
    assert (run.cut.files, run.cut.bytes) == (len(sizes), sum(sizes))
    after = tree_of(state)

    second = pruned(state, KEEP, SOURCE, NOW, dry=False)

    assert tree_of(state) == after
    assert (second.cut.tasks, second.cut.files, second.skipped) == ((), 0, ())


def tree_of_before(before: dict[str, bytes], slug: str) -> dict[str, bytes]:
    """The files of task `slug`'s folder in the tree `before` of the state folder."""
    prefix = f"tasks/{slug}/"
    return {
        path.removeprefix(prefix): body
        for path, body in before.items()
        if path.startswith(prefix)
    }


def cleanup_due(state: Path) -> None:
    """A landed task whose forge merged it and whose cleanup has not run."""
    ended(state, phase="merged")
    aged(state)


def dropped_with_no_cleanup(state: Path) -> None:
    """A dropped task whose cleanup never ran."""
    ended(state, status="dropped", phase="preparing")
    aged(state)


def written_handoff(state: Path) -> None:
    """A landed task whose session wrote its `handoff.md` at RECENT, after the cleanup."""
    ended(state)
    aged(state)
    handoff = state / "tasks" / SLUG / "handoff.md"
    handoff.write_text("the session's own part of the cleanup\n")
    dated(handoff, RECENT)


def woken_session(state: Path) -> None:
    """A landed task whose session Lem woke at RECENT."""
    ended(state)
    wake = acts.Wake(at=RECENT, session="s-1", why="merged", after_end=True)
    log.append(state / "tasks" / SLUG, wake)
    aged(state)


def journal_entry(state: Path) -> None:
    """A landed task with an entry of its journal at RECENT."""
    noted = StateNoted(at=RECENT, status="landed", line="the cleanup ended")
    ended(state, journal=(noted,))
    aged(state)


# Each row: the task, and the files that a run two hours later, with nothing new, removes.
ROWS: tuple[tuple[Callable[[Path], None], frozenset[str]], ...] = (
    (cleanup_due, frozenset()),
    (dropped_with_no_cleanup, frozenset()),
    (written_handoff, frozenset(GONE)),
    (woken_session, frozenset(GONE)),
    (journal_entry, frozenset(GONE)),
)


@pytest.mark.parametrize(
    ("given", "later"), ROWS, ids=[given.__name__ for given, _ in ROWS]
)
def test_a_task_whose_landing_has_not_ended_or_that_had_activity_in_the_hour_keeps_every_file(
    given: Callable[[Path], None], later: frozenset[str], tmp_path: Path
) -> None:
    """Criterion 6: the run at NOW cuts nothing of a task whose cleanup has not ended, or whose
    folder, session or journal had activity in the last hour; the run two hours later cuts the
    task that has had no activity since."""
    state = state_of(tmp_path)
    given(state)
    folder = state / "tasks" / SLUG
    before = tree_of(folder)

    first = pruned(state, KEEP, SOURCE, NOW, dry=False)

    assert tree_of(folder) == before
    assert first.cut.tasks == ()

    second = pruned(state, KEEP, SOURCE, LATER, dry=False)

    assert {name for _, files in cut_of(second) for name in files} == later


def test_a_write_after_the_walk_stops_the_cut_at_that_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 6: an agent writes a file of the folder after the cut walked it and before
    the cut removes that file; the file stays with its bytes, the run names it among what it
    skipped, and the run two hours later removes it."""
    state = state_of(tmp_path)
    ended(state)
    aged(state)
    folder = state / "tasks" / SLUG
    late = folder / EXPERT
    walked = listing.listing

    def walk_then_write(removal: Removal, top: Path) -> tuple[listing.Listed, ...]:
        found = walked(removal, top)
        late.write_text("the agent's late answer\n")
        dated(late, RECENT)
        return found

    monkeypatch.setattr(listing, "listing", walk_then_write)

    first = pruned(state, KEEP, SOURCE, NOW, dry=False)

    assert late.is_file()
    assert late.read_text() == "the agent's late answer\n"
    assert f"tasks/{SLUG}/{EXPERT}" in {one.path for one in first.skipped}
    monkeypatch.setattr(listing, "listing", walked)

    second = pruned(state, KEEP, SOURCE, LATER, dry=False)

    assert not late.exists()
    assert {name for _, files in cut_of(second) for name in files} >= {EXPERT}


def test_the_cut_writes_nothing_into_the_record(tmp_path: Path) -> None:
    """Criterion 8: after the cut, `task.json` has the bytes it had before it, so the release
    before reads the record it read."""
    state = state_of(tmp_path)
    ended(state)
    aged(state)
    path = state / "tasks" / SLUG / "task.json"
    before = path.read_bytes()

    run = pruned(state, KEEP, SOURCE, NOW, dry=False)

    assert path.is_file()
    assert path.read_bytes() == before
    assert run.cut.files == len(GONE)


def test_the_approved_mockup_stays_at_each_cut_and_the_earlier_versions_go(
    tmp_path: Path,
) -> None:
    """Criterion 7 of `docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`: the landed
    Update task's `directions.md` names `mockup-2.html`, the version the owner called right. The
    cut reads that line from the folder, keeps `directions.md` and `mockup-2.html` and removes
    `mockup-1.html`; a second cut, two hours later, cuts a new log and still keeps both."""
    state = state_of(tmp_path)
    ended(state)
    folder = state / "tasks" / SLUG
    (folder / "directions.md").write_text(
        '# Directions\n\n- The approved mockup: `mockup-2.html` (his "it is right")\n'
    )
    for name in ("mockup-1.html", "mockup-2.html"):
        (folder / name).write_text(f"<p>{name}: Mockup, not the product</p>\n")
    aged(state)

    first = pruned(state, KEEP, SOURCE, NOW, dry=False)

    kept = {"task.json", tasks.LOCK, *KEPT, "directions.md", "mockup-2.html"}
    assert cut_of(first) == {(SLUG, frozenset((*GONE, "mockup-1.html")))}
    assert sorted(tree_of(folder)) == sorted(kept)
    # a log of a later run, so that the second cut has a file to cut
    (folder / "reviews" / "round-1.log").write_text("round 1 again\n")
    aged(state)

    second = pruned(state, KEEP, SOURCE, LATER, dry=False)

    assert cut_of(second) == {(SLUG, frozenset(("reviews/round-1.log",)))}
    assert sorted(tree_of(folder)) == sorted(kept)
