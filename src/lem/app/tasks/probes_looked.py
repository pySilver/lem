"""The look before a probe's removal (`probes_gone.py`): the processes that run in that probe,
those whose working folder or executable is inside it.

This command and the processes above it are the caller, and are not looked at: the session that
runs `lem probe remove` holds no probe by that. A process is named by its pid and its program,
never by its arguments: a test server can take a token as an argument, and a refusal's words
reach the server's log and the record. A process this user may not read is read as far as it
can be: a folder it does not give is not looked at.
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
    """The pids of this process and of each above it."""
    own = psutil.Process()
    return frozenset((own.pid, *(one.pid for one in own.parents())))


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


def holders(folder: Path, running: Sequence[Seen]) -> list[str]:
    """The processes of `running` whose folders are inside `folder`, by their names."""
    return [
        named
        for named, folders in running
        if any(one.is_relative_to(folder) for one in folders)
    ]


def looked(probe: Path) -> list[str]:
    """The processes that run in `probe` when its turn comes."""
    return holders(probe.resolve(), processes())
