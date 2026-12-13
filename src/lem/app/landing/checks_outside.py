"""The test runs of a repository that hold no place: the measure of how often a test run of the
machine goes past the count of `load.slots` (`checks_place.py`).

At each take of a place, one look at the process table: a process in the repository (its main
checkout or a worktree under it) whose command starts with an entry of `checks.tests` of the
main checkout, by the load fence's rule (`hooks/test_runs.py`), and that has no holder of a
place above it, is outside the count: a test behind `bash -c`, a script, `make test`, or a
command the fence does not read. The take writes their number into its line of `places.log`. A
repository where Lem is not set up (`team_of` refuses it as `no-settings`) names no test command
and has none; every other refusal of the team's settings, `settings-base` among them, stops the
take with it.
"""

from typing import TYPE_CHECKING, Any

import psutil

from lem.hooks import test_runs
from lem.kernel.errors import Refusal
from lem.settings.load import team_of

if TYPE_CHECKING:
    from collections.abc import Collection
    from pathlib import Path

# The refusal of a repository where Lem is not set up (`load.team_of`).
NO_SETTINGS = "no-settings"


def counted(repo: Path, holders: Collection[int]) -> int:
    """How many test runs of `repo` run now with no holder of a place above them."""
    try:
        team = team_of(repo)
    except Refusal as refused:
        if refused.code == NO_SETTINGS:
            return 0
        raise
    entries = test_runs.entries_of(list(team.checks.tests))
    if not entries:
        return 0
    held = frozenset(holders)
    found = psutil.process_iter()
    return sum(outside(process, repo, entries, held) for process in found)


def outside(
    process: psutil.Process,
    repo: Path,
    entries: tuple[test_runs.Entry, ...],
    held: frozenset[int],
) -> bool:
    """Whether `process` is a test run of `repo` with no holder of a place above it or in it."""
    read = facts(process)
    if read is None:
        return False
    words = list(read.get("cmdline") or ())
    where = read.get("cwd") or ""
    if not where.startswith(str(repo)):
        return False
    if not any(test_runs.begins(words, entry) for entry in entries):
        return False
    try:
        above = {parent.pid for parent in process.parents()}
    except psutil.Error:
        return False
    return held.isdisjoint({*above, process.pid})


def facts(process: psutil.Process) -> dict[str, Any] | None:
    """The command line and the folder of `process`, or None when it ended during the read.

    On macOS, psutil raises `SystemError` ("<built-in function proc_cmdline> returned a result
    with an exception set") in place of `NoSuchProcess` when the process ends while it reads the
    command line. A process that still runs after that error is a fault of its own, and it goes on
    up. The read is here and not in `psutil.process_iter`, whose generator ends at the first error.
    """
    try:
        return process.as_dict(["cmdline", "cwd"])
    except psutil.NoSuchProcess:
        return None
    except SystemError:
        if process.is_running():
            raise
        return None
