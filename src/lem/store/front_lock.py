"""The run lock of the board server's run at the front of the merge line, `tasks/SLUG/front.lock`
(`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 3, "The run lock").

The process of `lem land run SLUG --front` holds it with `flock` for its whole life, and the file
names that process while it is held (the step, `front`, its process id and since when), as the
step lock of `steps.py` does; it is empty after. The board's front duty starts no run while it is
held, and a second process that finds it held takes no step at all. It keeps a second run out
between two steps of the first, and before the first takes its `start`, when no step lock is held:
a board server that starts again during a run (each update of Lem, each merge of Lem on a Mac that
runs `main`) would start one there. The lock is the open file's, so it ends with its process, and
no process the run starts holds it. A lock file is no key of a record.
"""

import os
from contextlib import contextmanager
from typing import TYPE_CHECKING

from lem.kernel import locks
from lem.kernel.errors import Refusal
from lem.store import guard, places, steps

if TYPE_CHECKING:
    from collections.abc import Generator
    from pathlib import Path

    from lem.records.base import Moment

LOCK = "front.lock"
STEP = "front"
CODE = "front-held"


def path_of(state: Path, slug: str) -> Path:
    """The run lock of the task `slug` in the state folder `state`."""
    return places.task_folder(state, slug) / LOCK


def holder(state: Path, slug: str) -> steps.Holder | None:
    """The process that holds the run lock of the task `slug` now; None while none does."""
    return steps.holder_of(path_of(state, slug))


@contextmanager
def held(state: Path, slug: str, now: Moment) -> Generator[steps.Holder]:
    """Hold the run lock of the task `slug` for this process's life in the block; refused at
    once while another process holds it."""
    path = path_of(state, slug)
    guard.writable(state)
    with steps.opened(path, slug, STEP) as stream:
        if not locks.taken(stream):
            raise Refusal(
                CODE,
                f"another run of the board's server at the front of the merge line holds "
                f"{slug}: {steps.holder_of(path)}",
                "nothing to do: that run takes the steps",
            )
        named = steps.Holder(step=STEP, pid=os.getpid(), since=now)
        with steps.named(stream, named):
            yield named
