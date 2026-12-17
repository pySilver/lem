"""The look before a probe's removal (`probes_gone.py`): the processes that run in that probe,
those whose working folder or executable is inside it.

This command and the processes above it are the caller, and are not looked at: the session that
runs `lem probe remove` holds no probe by that. A process is named by its pid and its program,
never by its arguments: a test server can take a token as an argument, and a refusal's words
reach the server's log and the record. A process this user may not read is read as far as it
can be: a folder it does not give is not looked at.

A folder is inside a probe by its text, or by the disk: the path that named the probe keeps the
letter case the developer typed (`lem --repo ~/w/SHOP`), and the system gives a process's folder
in the case of the disk (`~/w/shop`), which on macOS's default volume is the same folder. Only
the folder at the probe's depth is compared on the disk, and only when it has the probe's own
name, which Lem made and the disk keeps as it was written: a look stats the folder of another
process only when it has that name.
"""

from pathlib import Path
from typing import TYPE_CHECKING, Any

import psutil

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

ATTRS = ("pid", "name", "cwd", "exe")

# A process as a refusal names it, and the folders it runs from.
type Seen = tuple[str, tuple[Path, ...]]


def caller() -> frozenset[int]:
    """The pids of this process and of each above it, up to one that ends during the walk:
    those above it are no longer above this process, and are looked at as any other."""
    own = psutil.Process()
    found = {own.pid}
    above = above_of(own)
    while above is not None:
        found.add(above.pid)
        above = above_of(above)
    return frozenset(found)


def above_of(process: psutil.Process) -> psutil.Process | None:
    """The process above `process`; None at the top, or when `process` ended (psutil reads its
    parent's pid with no guard against that)."""
    try:
        return process.parent()
    except psutil.NoSuchProcess:
        return None


def seen(facts: Mapping[str, Any]) -> Seen:
    """A process as `pid N (PROGRAM)`, and its working folder and executable."""
    pid, program = facts["pid"], facts["name"] or "unnamed"
    given = (facts["cwd"], facts["exe"])
    folders = tuple(Path(one) for one in given if one)
    return f"pid {pid} ({program})", folders


def read(process: psutil.Process) -> Seen | None:
    """On macOS, psutil can raise SystemError when a process ends while it reads the
    command line for a long name. Skip it only if the same process has ended.
    """
    try:
        facts = process.as_dict(attrs=ATTRS, ad_value=None)
    except SystemError:
        if process.is_running():
            raise
        return None
    return seen(facts)


def processes() -> tuple[Seen, ...]:
    """Every process of the machine but the caller's, as `seen` gives it.

    Start with a fresh `Process` for each pid on each look. `process_iter` reuses a
    `Process`, whose `exe` can still name the program from before an `exec`.
    """
    skipped = caller()
    found: list[Seen] = []
    for pid in psutil.pids():
        if pid in skipped:
            continue
        try:
            current = read(psutil.Process(pid))
        except psutil.NoSuchProcess:
            continue
        if current is not None:
            found.append(current)
    return tuple(found)


def inside(folder: Path, probe: Path) -> bool:
    """Whether `folder` is the probe `probe` or under it: by its text, or by its folder at the
    probe's depth, which has the probe's name and is the probe's folder on the disk."""
    if folder.is_relative_to(probe):
        return True
    at_depth = Path(*folder.parts[: len(probe.parts)])
    if at_depth.name != probe.name:
        return False
    try:
        return at_depth.samefile(probe)
    except OSError:
        return False


def holders(folder: Path, running: Sequence[Seen]) -> list[str]:
    """The processes of `running` whose folders are inside `folder`, by their names."""
    return [
        named
        for named, folders in running
        if any(inside(one, folder) for one in folders)
    ]


def looked(probe: Path) -> list[str]:
    """The processes that run in `probe` when its turn comes."""
    return holders(probe.resolve(), processes())
