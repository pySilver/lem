"""The test runs of a repository that hold no place: the measure of how often a test run of the
machine goes past the count of `load.slots` (`checks_place.py`).

At each take of a place, one look at the process table: a process in the repository (its main
checkout or a worktree under it) whose command starts with an entry of `checks.tests` of the
main checkout, by the load fence's rule (`hooks/test_runs.py`), and that has no holder of a
place above it, is outside the count: a test behind a script, a command the list does not name
(`make test` with only `pytest` listed), or another command the fence does not read. The take
writes their number into its line of `places.log`. A repository where Lem is not set up
(`team_of` refuses it as `no-settings`) names no test command and has none; every other refusal
of the team's settings, `settings-base` among them, stops the take with it.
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
# A worker can take a place but lack permission to measure other processes.
UNREAD = -1


def counted(repo: Path, holders: Collection[int]) -> int:
    """Count runs outside the gate. A denied process table gives UNREAD in the log."""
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
    try:
        return sum(
            outside(process, repo, entries, held) for process in psutil.process_iter()
        )
    except PermissionError, psutil.AccessDenied:
        return UNREAD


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
    """Read the command and folder here: an error would end `psutil.process_iter`. On macOS a
    process that ends during the read can give `SystemError` in place of `NoSuchProcess`.
    Return None if it ended and raise if it still runs.
    """
    try:
        return process.as_dict(["cmdline", "cwd"])
    except psutil.NoSuchProcess:
        return None
    except SystemError:
        if process.is_running():
            raise
        return None
