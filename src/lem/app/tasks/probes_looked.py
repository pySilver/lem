"""The look before a probe's removal (`probes_gone.py`): the processes that run in each probe,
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


def processes() -> tuple[Seen, ...]:
    """Every process of the machine but the caller's, as `seen` gives it."""
    skipped = caller()
    listed = psutil.process_iter(list(ATTRS), ad_value=None)
    infos = (one.info for one in listed)
    return tuple(seen(facts) for facts in infos if facts["pid"] not in skipped)


def holders(folder: Path, running: Sequence[Seen]) -> list[str]:
    """The processes of `running` whose folders are inside `folder`, by their names."""
    return [
        named
        for named, folders in running
        if any(one.is_relative_to(folder) for one in folders)
    ]


def looked(probes: Sequence[Path]) -> dict[Path, list[str]]:
    """For each probe, the processes that run in it: one look over the processes for all."""
    running = processes()
    return {probe: holders(probe.resolve(), running) for probe in probes}
