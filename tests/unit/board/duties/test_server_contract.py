"""The duties of the board server, one row each of the merged list's area 12 (C196 to C200):
a failed duty or one workspace's failed Inbox look stops no other, the server cleans only a
task it takes and one at a time, books a merge on GitHub once, runs one merge for each task and
one cleanup for each workspace, and after a merge wakes no open task that has no conflict.

Each row runs on a workspace in the test's own folder, on the fakes: no port, no real session,
no forge and no Inbox command; a cleanup's or a merge's thread waits on an event the row sets.
"""

import threading
from datetime import timedelta
from functools import partial
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.records import MOMENT, record
from lem.addons.inbox import schedule
from lem.addons.inbox.records import Record as InboxRecord
from lem.board.duties import clean, conflict, forge, forge_book, runner, text
from lem.board.duties.memory import Kept
from lem.ports.forge_facts import Pull
from lem.records.holds import Blocked
from lem.records.landing.record import Landing, Phase
from lem.records.tickets import Ticket
from lem.store import tasks
from unit.board.duties.world import (
    PULL,
    duty_of,
    looked,
    opened,
    woken,
    worktree_of,
)
from unit.owner.looked import proposed
from unit.sessions.world import here_of, made

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.app.sessions.here import Here

# One row of the table: a case of its own, on the test's folder and its monkeypatch.
type Row = Callable[[Path, pytest.MonkeyPatch], None]
HOUR = MOMENT + timedelta(hours=1)
SLUG = "export-notes"


def a_failed_duty_leaves_the_next_its_turn(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """C196: the duty after a failed one runs in the same tick, and the failure is the failed
    duty's problem on the board."""
    duty = duty_of(here_of(tmp_path), MOMENT)
    following = Mock()
    monkeypatch.setattr(runner, "DUTIES", (text.__name__, clean.__name__))
    monkeypatch.setattr(text, "tick", Mock(side_effect=RuntimeError("text broke")))
    monkeypatch.setattr(clean, "tick", following)
    runner.ticked(duty)
    following.assert_called_once_with(duty)
    assert duty.kept.problems == {
        "text": "the board's duty text failed: RuntimeError: text broke"
    }


def one_inbox_fault_leaves_the_next_look(
    error: Exception,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    raised: bool,
) -> None:
    """X086: the first workspace's look at the Inbox raises `error`, the second workspace is
    still looked at, and each workspace's report names its own result; then the cycle raises
    that same `error` when `raised`, for the server's loop to log its traceback, and nothing
    otherwise. The owner's words step is a stand-in, so that no Inbox command runs."""
    listed = tuple(
        schedule.Target(
            where=here_of(tmp_path / name).where, url=None, host="studio", name=name
        )
        for name in ("first", "next")
    )
    looks = Mock(side_effect=(error, InboxRecord()))
    monkeypatch.setattr(schedule.workspace, "tick", looks)
    monkeypatch.setattr(schedule, "heard_of", lambda found, _now: (None,) * len(found))
    reports: list[tuple[str, str | None]] = []
    looked_at_all = partial(
        schedule.cycle, lambda: listed, lambda name, line: reports.append((name, line))
    )
    if raised:
        with pytest.raises(type(error)) as caught:
            looked_at_all()
        assert caught.value is error
    else:
        looked_at_all()
    assert [call.args[0] for call in looks.call_args_list] == [
        target.where for target in listed
    ]
    assert reports == [
        ("*", None),
        ("first", f"{type(error).__name__}: the first look failed"),
        ("next", None),
    ]


def cleaned_only_when_taken(
    fields: dict[str, object],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    feature: bool = False,
    phase: Phase = "merged",
) -> None:
    """C197: a task whose landing is at `phase`, the forge's merge by default, with `fields`
    over a landed one, is cleaned by the server only with no hold, no ticket, no feature and no
    part of one, and while its landing is settled with the cleanup due: after the forge's merge,
    and not once the landing ended; `feature` makes the part `export-part`, which its `after`
    names, name it. The cleanup's start is a stand-in, so that no thread runs."""
    here = here_of(tmp_path)
    task = record(SLUG, **{"status": "landed", **fields})
    tasks.create(here.where.state, replace(task, landing=Landing(phase=phase)))
    if feature:
        tasks.create(here.where.state, record("export-part", part_of=SLUG))
    started = Mock(return_value=True)
    monkeypatch.setattr(clean, "started", started)
    duty = duty_of(here, MOMENT)
    clean.tick(duty)
    taken = not fields and not feature and phase == "merged"
    assert started.call_args_list == ([((duty, SLUG),)] if taken else [])


def cleaned_one_at_a_time(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """C197: of two tasks whose cleanup the server takes, one tick starts one."""
    here = here_of(tmp_path)
    for slug in (SLUG, "import-notes"):
        task = record(slug, status="landed")
        tasks.create(here.where.state, replace(task, landing=Landing(phase="merged")))
    started = Mock(return_value=True)
    monkeypatch.setattr(clean, "started", started)
    clean.tick(duty_of(here, MOMENT))
    assert started.call_count == 1


def booked_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """C198: a pull request merged on GitHub is booked once over two looks at the forge, the
    second one when the look is due again; the bookkeeping is a stand-in."""
    here = here_of(tmp_path)
    opened(here, SLUG, proposed=proposed())
    local = here.ports.forge
    assert isinstance(local, LocalForge)
    local.pulls[PULL.number] = Pull(
        number=PULL.number,
        url=PULL.url,
        title=PULL.title,
        state="merged",
        head="b" * 40,
        head_ref=f"feat/{SLUG}",
        base="main",
        mergeable="mergeable",
    )
    book = Mock()
    monkeypatch.setattr(forge_book.merged, "run", book)
    kept = Kept()
    for minutes in (0, 3):
        forge.tick(duty_of(here, MOMENT + timedelta(minutes=minutes), kept))
    assert kept.looked == MOMENT + timedelta(minutes=3)
    book.assert_called_once_with(here.where.checkout, SLUG)


def one_merge_a_task_and_one_cleanup_a_workspace(
    _tmp_path: Path, _monkeypatch: pytest.MonkeyPatch
) -> None:
    """C199: a second merge of a task is refused while its first runs, and another task's
    merge starts; a cleanup is refused while another runs in the workspace, and starts once
    that one ended."""
    kept = Kept()
    ended = threading.Event()
    runs = [threading.Thread(target=ended.wait) for _ in range(5)]
    try:
        merges = [
            kept.start_merge(SLUG, runs[0]),
            kept.start_merge(SLUG, runs[1]),
            kept.start_merge("import-notes", runs[2]),
        ]
        cleanups = [
            kept.start_clean(SLUG, runs[3]),
            kept.start_clean("import-notes", runs[4]),
        ]
    finally:
        ended.set()
        for run in runs:
            if run.ident is not None:
                run.join()
    assert merges == [True, False, True]
    assert cleanups == [True, False]
    assert kept.start_clean("import-notes", runs[4])
    runs[4].join()


def no_wake_after_a_merge_without_a_conflict(
    tmp_path: Path, _monkeypatch: pytest.MonkeyPatch
) -> None:
    """C200: in the tick that sees a task landed by a merge, which wakes that task's session
    for its end, an open task whose pull request GitHub calls mergeable gets no wake."""
    here: Here = here_of(tmp_path)
    made(here, SLUG, status="landed", since=MOMENT + timedelta(minutes=5))
    worktree_of(here, SLUG)
    opened(here, "import-notes", proposed=proposed())
    looked(here, "import-notes", "MERGEABLE")
    conflict.tick(duty_of(here, HOUR))
    assert woken(here, SLUG) == [("merged", None)]
    assert woken(here, "import-notes") == []


ROWS: dict[str, Row] = {
    "C196": a_failed_duty_leaves_the_next_its_turn,
    "X086-oserror": partial(
        one_inbox_fault_leaves_the_next_look,
        OSError("the first look failed"),
        raised=False,
    ),
    "X086-runtimeerror": partial(
        one_inbox_fault_leaves_the_next_look,
        RuntimeError("the first look failed"),
        raised=True,
    ),
    "C197-cleans": partial(cleaned_only_when_taken, {}),
    "C197-hold": partial(
        cleaned_only_when_taken,
        {"hold": Blocked(why="a red base", fix="repair the base", since=MOMENT)},
    ),
    "C197-ticket": partial(
        cleaned_only_when_taken, {"ticket": Ticket(tracker="linear", id="SHOP-4")}
    ),
    "C197-feature": partial(
        cleaned_only_when_taken, {"after": ("export-part",)}, feature=True
    ),
    "C197-part": partial(cleaned_only_when_taken, {"part_of": "notes"}),
    "C197-not-landed": partial(cleaned_only_when_taken, {"status": "open"}),
    "C197-ended": partial(cleaned_only_when_taken, {}, phase="ended"),
    "C197-before-merge": partial(cleaned_only_when_taken, {}, phase="open"),
    "C197-one-at-a-time": cleaned_one_at_a_time,
    "C198": booked_once,
    "C199": one_merge_a_task_and_one_cleanup_a_workspace,
    "C200": no_wake_after_a_merge_without_a_conflict,
}


@pytest.mark.parametrize("row", ROWS.values(), ids=ROWS.keys())
def test_duties(row: Row, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    row(tmp_path, monkeypatch)
