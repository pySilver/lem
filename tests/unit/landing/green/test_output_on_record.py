"""The output on record is the recorded run's: criteria 1 and 2 of the task keep-recorded-output.
After a run of the check of the criteria, whether its record write is refused or saved, the files
of `red/` are those the record names, each with the words of the run on record. Each row runs
`checks_criteria.red` on a task whose record names run 0's files, with a test that prints its
run's words and, once, while it runs, writes the record as another writer: a newer Lem that
raises its form, or a decision logged. Its git makes each place as a folder; the record lock and
the check lock are the kernel's."""

import contextlib
import sys
from datetime import timedelta
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

import pytest

from fakes.records import MOMENT
from lem.app.landing import checks_criteria, checks_red_run, checks_red_words
from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.records.criteria import Criteria
from lem.records.criterion import Criterion
from lem.records.red import Inputs, Red, RedTest
from lem.store import forms, places, tasks
from unit.landing.worlds import BASE, TIP
from unit.task.spaces import made, workspace

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.records.record import Record

SLUG = "gift-note"
# A marker that only the branch place holds, so the test passes there and fails on the base.
MARKER = "branch.txt"
BASE_LOG = "red/criterion-1.1-base.log"
# The words each run's test prints, by the moment the run is written at: run 0 is on record.
FIRST, SECOND = MOMENT + timedelta(hours=1), MOMENT + timedelta(hours=2)
WORDS = {
    MOMENT: b"run 0: AssertionError: the gift has no note\n",
    FIRST: b"run 1: AssertionError: the gift has no note\n",
    SECOND: b"run 2: AssertionError: the gift has no note\n",
}
# The other writer, run once by the test while it runs: it writes the record only while the
# record lock is free, so that a lock held over the tests shows as its write missing.
WRITER = """
import sys
from datetime import UTC, datetime
from pathlib import Path

import msgspec

from lem.kernel import locks
from lem.model.decisions import log
from lem.store import forms, places, tasks

state, slug, act, words, once = sys.argv[1:6]
state = Path(state)
if not Path(once).exists():
    Path(once).touch()
    with locks.tried(places.task_folder(state, slug) / tasks.LOCK) as free:
        held = free is None
    if held:
        print("the record lock is held while the test runs")
    elif act == "form":
        tasks.applied(
            state,
            slug,
            lambda found: msgspec.structs.replace(found, schema=forms.NEWEST + 1),
        )
    else:
        asked = log.Logged(what="a word", chose="this one", why="a reason", by="lem")
        tasks.applied(
            state,
            slug,
            lambda found: log.logged(found, asked=asked, now=datetime.now(UTC)),
        )
sys.stdout.buffer.write(Path(words).read_bytes())
sys.exit(0 if Path("branch.txt").exists() else 1)
"""


class Row(NamedTuple):
    """What the other writer does while the first run's test runs (`form` or `decision`),
    whether a second run starts while the first is at its prune, the code the first run is
    refused with or the name of the error it ends with, or None, whether the other writer's
    write is on the record after, and the error the sync of the record's rename raises."""

    act: str
    paused: bool
    refused: str | None
    written: Callable[[Record], bool]
    fault: type[OSError] | None = None


ROWS = [
    pytest.param(
        Row(
            act="form",
            paused=False,
            refused="record-form",
            written=lambda record: record.schema == forms.NEWEST + 1,
        ),
        id="c1-a-newer-lem-raises-the-form-while-the-tests-run",
    ),
    pytest.param(
        Row(
            act="decision",
            paused=True,
            refused=None,
            written=lambda record: len(record.task.decisions) == 1,
        ),
        id="c2-a-second-run-while-the-first-is-at-its-prune",
    ),
    pytest.param(
        Row(
            act="decision",
            paused=False,
            refused="OSError",
            written=lambda record: len(record.task.decisions) == 1,
            fault=OSError,
        ),
        id="c2-an-error-of-the-sync-after-the-record-s-rename",
    ),
    pytest.param(
        Row(
            act="decision",
            paused=False,
            refused="InterruptedError",
            written=lambda record: len(record.task.decisions) == 1,
            fault=InterruptedError,
        ),
        id="c2-a-stop-in-the-sync-after-the-record-s-rename",
    ),
]
# The real sync of a folder, which a row's stand-in calls before its error.
SYNC = files.sync_folder


def made_place(_run: checks_red_run.Run, _where: Path, *args: str) -> None:
    """Stand in for the run's git: `worktree add` makes the place as a folder, with the
    marker in the branch's."""
    if args[:2] == ("worktree", "add"):
        place = Path(args[-2])
        place.mkdir(parents=True)
        if place.name.endswith(".red-tip"):
            (place / MARKER).touch()


def recorded(space: places.Workspace, command: str) -> Record:
    """The task, whose record holds run 0 of its one test, with run 0's files in `red/`."""
    zero = branch_name(WORDS[MOMENT])
    test = RedTest(
        criterion=1,
        command=command,
        on_branch=0,
        on_base=1,
        base_output=BASE_LOG,
        branch_output=zero,
        branch_digest="0" * 64,
    )
    red = Red(
        ok=True,
        at=MOMENT,
        digest="d1",
        inputs=Inputs(tip=TIP, base=BASE),
        tests=(test,),
    )
    criterion = Criterion(number=1, text="The gift has its note.")
    criteria = Criteria(criteria=(criterion,), digest="d1", red=red)
    record = made(space, SLUG, criteria=criteria)
    folder = places.task_folder(space.state, SLUG)
    for name in (BASE_LOG, zero):
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(WORDS[MOMENT])
    return record


def branch_name(words: bytes) -> str:
    """A name of run 0's branch file, of the form a run gives it."""
    return f"red/criterion-1.1-branch-{words.hex()[:12]}.log"


def synced(fault: type[OSError], record: Path, folder: Path) -> None:
    """Sync `folder`, then raise `fault` when it is the task's folder of the `record`, as the
    sync after the rename of the record's write can: the record is on disk already."""
    SYNC(folder)
    if folder == record.parent:
        raise fault("the sync after the record's rename failed")


def kept(folder: Path) -> dict[str, bytes]:
    """Each file of `red/` in the task's `folder`, by its name there, with its bytes."""
    found = sorted((folder / checks_red_words.KEPT).rglob("*"))
    return {
        str(path.relative_to(folder)): path.read_bytes()
        for path in found
        if path.is_file()
    }


@pytest.mark.parametrize("row", ROWS)
def test_the_files_of_red_are_the_recorded_run_s(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, row: Row
) -> None:
    words, once, script = tmp_path / "words", tmp_path / "once", tmp_path / "writer.py"
    script.write_text(WRITER)
    space = workspace(tmp_path / "shop")
    command = (
        f"'{sys.executable}' -I -B '{script}' '{space.state}' {SLUG} "
        f"{row.act} '{words}' '{once}'"
    )
    record = recorded(space, command)
    folder = places.task_folder(space.state, SLUG)
    tests = (RedTest(criterion=1, command=command),)
    run = checks_red_run.Run(
        checkout=space.checkout,
        folder=folder,
        found=Inputs(tip=TIP, base=BASE),
        tests=tests,
        without=(),
        digest="d1",
        laid=(),
        changed=(),
        kept=checks_red_words.kept_files(folder, TIP, tests),
    )
    monkeypatch.setattr(checks_criteria, "prepared", lambda *_: run)
    monkeypatch.setattr(checks_red_run.Run, "git", made_place)
    prune = checks_red_words.pruned
    later: list[bool] = []

    def paused(at: Path, ran: tuple[RedTest, ...]) -> None:
        """Run 1 waits at its prune while run 2 runs to its end, or is refused."""
        if row.paused and not later:
            later.append(True)
            words.write_bytes(WORDS[SECOND])
            with contextlib.suppress(Refusal):
                checks_criteria.red(space, tasks.read(space.state, SLUG), SECOND)
        prune(at, ran)

    monkeypatch.setattr(checks_red_words, "pruned", paused)
    unpruned: dict[str, bytes] = {}
    if row.fault is not None:
        monkeypatch.setattr(
            files, "sync_folder", partial(synced, row.fault, folder / tasks.RECORD)
        )
        # The error ends the run before its prune, so run 0's files stay.
        unpruned = kept(folder)
    words.write_bytes(WORDS[FIRST])
    try:
        checks_criteria.red(space, record, FIRST)
    except Refusal as refusal:
        code = refusal.code
    except OSError as fault:
        # A stop comes back as the check's own kind of stop, a subclass of its error.
        assert row.fault is not None, fault
        assert isinstance(fault, row.fault), fault
        code = row.fault.__name__
    else:
        code = None
    assert code == row.refused
    after = tasks.read(space.state, SLUG)
    assert row.written(after), after
    on_record = after.task.criteria.red
    assert on_record is not None
    [test] = on_record.tests
    named = {test.base_output, test.branch_output}
    spoken = WORDS[on_record.at]
    on_disk = dict.fromkeys(sorted(str(name) for name in named), spoken)
    assert kept(folder) == unpruned | on_disk
