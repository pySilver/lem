"""The levels of Lem's tests (the design's part 8), and what each one runs.

A level is a folder of `tests/`, but `gates`, whose cases are `tests/gates.py`, and `full`, gates
and every level whose folder exists, one after the other, each in a child of its own with the
workers it takes alone. The entry gives pytest only what this module chose, and adds up a full
run's levels with what this module reads of each child's end.
"""

import fcntl
import json
import sys
from contextlib import AbstractContextManager, contextmanager, nullcontext
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from lem.store.places import common_dir

if TYPE_CHECKING:
    from collections.abc import Generator, Mapping, Sequence

# The levels with a folder of their own, in the order a full run takes them.
FOLDERS = ("unit", "model", "histories", "contract", "journeys", "hooks", "browser")
# A level's other folders: the ledger's check is a unit case of its own folder.
BESIDE = (("unit", ("ledger",)),)
LEVELS = ("gates", *FOLDERS, "full")
# Use four pytest-xdist workers for unit and journeys. On the owner's Mac (2026-11-25),
# 72 core unit cases took 19.1 s in one process and 9.5 s on four (load average 6 to 8).
# The journeys builder measured 1,155 s in one process (load average 9 to 20). The trial in
# the fast-journeys brief passed all 277 cases in 368 s on four. Use the tested count.
WORKERS = 4
# One full run at a time on a machine: two at once took the load average over 400 and slowed
# every time-bound check (the design's part 8). A fixed path, read before the entry sets TMPDIR.
FULL_LOCK = Path("/tmp/lem-full-run.lock")
# What a level's child leaves in its temporary root: the mark that pytest returned, which the
# entry's `run_pytest` writes, and the counts of its cases, which conftest's `Lines` writes.
COMPLETED = "completed"
COUNTS = "counts.json"
COUNTED = ("collected", "passed", "skipped", "failed", "uncollected", "problems")
# Why a level whose child exited has no result when pytest never returned.
NO_MARK = "no completed mark"


class WrongCall(Exception):
    """A selection the entry refuses, with the line that says why and what to run instead."""


def selection(tests: Path, level: str, paths: list[str]) -> list[str]:
    """What pytest collects for `level`: PATHS when the level takes them, each a file or folder
    inside the level's folder (a file may name a case after `::`), else the level's folder."""
    gates = str(tests / "gates.py")
    if level in {"gates", "full"}:
        if paths:
            raise WrongCall(
                f"--level {level} takes no paths: run it alone, or name a level "
                "with a folder (--level unit tests/unit/core)"
            )
        folders = [str(found) for name in FOLDERS for found in folders_of(tests, name)]
        return [gates] if level == "gates" else [gates, *folders]
    folders = folders_of(tests, level)
    if not folders:
        raise WrongCall(
            f"{tests / level} does not exist: the level {level} has no case yet"
        )
    return [inside(folders, path) for path in paths] or [
        str(found) for found in folders
    ]


def folders_of(tests: Path, level: str) -> list[Path]:
    """The folders of `level` that exist: its own, and those `BESIDE` gives it."""
    beside = next((names for name, names in BESIDE if name == level), ())
    named = (tests / name for name in (level, *beside))
    return [folder for folder in named if folder.is_dir()]


def inside(folders: list[Path], path: str) -> str:
    """`path` made absolute, when its file or folder is in one of `folders`."""
    where, *case = path.split("::")
    resolved = Path(where).resolve()
    shown = ", ".join(map(str, folders))
    if not resolved.exists():
        raise WrongCall(f"{resolved} does not exist: name a file or folder of {shown}")
    if not any(resolved.is_relative_to(folder) for folder in folders):
        raise WrongCall(
            f"{resolved} is not in {shown}: run it with the level of its folder"
        )
    return "::".join((str(resolved), *case))


def real_state(tests: Path) -> Path | None:
    """The state folder of the checkout the tests are in (its main checkout, from a worktree
    too), which the owner's board server reads; None outside a repository."""
    found = next(
        (above / ".git" for above in tests.parents if (above / ".git").exists()), None
    )
    return None if found is None else common_dir(found).parent / ".lem" / "state"


def listing(state: Path | None) -> frozenset[str]:
    """What a run must leave as it found in the checkout's own state: the task folders, the
    files of this Lem's form in them, and its marker and claim lock."""
    if state is None or not (state / "tasks").is_dir():
        return frozenset()
    tasks = state / "tasks"
    found = {f"tasks/{entry.name}" for entry in tasks.iterdir()}
    found |= {
        str(path.relative_to(state))
        for name in ("task.json", "task.lock", "step.lock", "sessions.jsonl")
        for path in tasks.glob(f"*/{name}")
    }
    found |= {
        name
        for name in ("lem-state.json", "locks/workspace.lock")
        if (state / name).exists()
    }
    return frozenset(found)


def changed(state: Path | None, before: frozenset[str]) -> str | None:
    """The line that names what a run added to or removed from the checkout's own state."""
    after = listing(state)
    if after == before:
        return None
    added, removed = sorted(after - before), sorted(before - after)
    return (
        f"FAIL the run changed the checkout's own Lem state {state}: "
        f"added {', '.join(added) or 'nothing'}; removed {', '.join(removed) or 'nothing'}"
    )


@contextmanager
def full_run_lock(path: Path) -> Generator[None]:
    """Hold the machine's lock of a full run; wait, and say so, while another run holds it."""
    with path.open("a") as held:
        try:
            fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(
                f"waits for the full run that holds {path}", file=sys.stderr, flush=True
            )
            fcntl.flock(held, fcntl.LOCK_EX)
        yield


def parallel(level: str, *, snapshots: bool) -> list[str]:
    """xdist's workers for unit and journeys. Inline-snapshot writes in one process."""
    if level not in {"unit", "journeys"} or snapshots:
        return []
    return ["-p", "xdist", "--numprocesses", str(WORKERS)]


def lock_of(level: str) -> AbstractContextManager[None]:
    """The full run's lock for `--level full`, and none for any other level."""
    return full_run_lock(FULL_LOCK) if level == "full" else nullcontext()


def full_levels(tests: Path) -> list[tuple[str, list[str] | None]]:
    """The levels of a full run in their order, each with what pytest collects for it, or None
    for a level of `FOLDERS` with no folder, which a full run names and does not run."""
    return [
        ("gates", selection(tests, "gates", [])),
        *(
            (name, selection(tests, name, []) if folders_of(tests, name) else None)
            for name in FOLDERS
        ),
    ]


@dataclass(frozen=True)
class Ended:
    """How the child of one level of a full run ended: its exit status, its counts when it has
    a result, why it has none, and whether it left a trip of the fence that no case took."""

    name: str
    code: int
    counts: dict[str, int] | None = None
    why: str = ""
    untaken: bool = False

    @property
    def failed(self) -> bool:
        """Whether the level fails the full run."""
        if self.counts is None or self.code or self.untaken:
            return True
        return any(self.counts[key] for key in ("failed", "uncollected", "problems"))


def ended_of(name: str, root: Path, returncode: int) -> Ended:
    """The end of a level's child in `root`. It has a result only when the child exited, left
    the completed mark and left counts that read; a case that calls `os._exit`, a child a
    signal killed and a file that is missing or does not read leave a level with no result."""
    if returncode < 0:
        return Ended(name, 128 - returncode, why=f"ended by signal {-returncode}")
    if not (root / COMPLETED).is_file():
        return Ended(name, returncode, why=NO_MARK)
    try:
        read = json.loads((root / COUNTS).read_text())
        counts = {key: int(read[key]) for key in COUNTED}
    except OSError, ValueError, KeyError, TypeError:
        return Ended(name, returncode, why="no counts")
    return Ended(name, returncode, counts)


def counted(counts: Mapping[str, int]) -> str:
    """The four counts every level's line and the total give."""
    return (
        f"collected {counts['collected']}, passed {counts['passed']}, "
        f"skipped {counts['skipped']}, failed {counts['failed']}"
    )


def level_line(ended: Ended) -> str:
    """The line a full run prints after a level."""
    if ended.counts is None:
        return f"level {ended.name}: no result (exit {ended.code}), {ended.why}"
    line = f"level {ended.name}: {counted(ended.counts)}"
    uncollected = ended.counts["uncollected"]
    return f"{line}, not collected {uncollected}" if uncollected else line


def results(ended: Sequence[Ended]) -> list[tuple[Ended, dict[str, int]]]:
    """The levels that have a result, each with its counts."""
    return [(one, one.counts) for one in ended if one.counts is not None]


def total_line(ended: Sequence[Ended], *, state_changed: bool) -> str:
    """A full run's last line: the counts of the levels with a result added up, each level
    with a failed case or a file that did not collect named after its count, then the levels
    that failed for another problem, those with no result, and a change of the state."""
    counts = results(ended)

    def named(key: str) -> str:
        return ", ".join(f"{one.name} {own[key]}" for one, own in counts if own[key])

    sums = {key: sum(own[key] for _, own in counts) for key in COUNTED}
    parts = [f"total: {counted(sums)}"]
    if sums["failed"]:
        parts[0] = f"{parts[0]} ({named('failed')})"
    if sums["uncollected"]:
        parts.append(f"not collected {sums['uncollected']} ({named('uncollected')})")
    troubled = [
        one.name
        for one, own in counts
        if one.failed and not (own["failed"] or own["uncollected"])
    ]
    if troubled:
        parts.append(f"problems in {', '.join(troubled)}")
    missing = [one.name for one in ended if one.counts is None]
    if missing:
        parts.append(f"no result {len(missing)} ({', '.join(missing)})")
    if state_changed:
        parts.append("state changed")
    return ", ".join(parts)
