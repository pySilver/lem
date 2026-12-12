"""The claim of one attempt of a review round, and whether its runner still runs
(`docs/plans/2026-12-12-lem-shows-a-progress-bar.md`, task 2, and the plan talk's questions 2, 5
and 6).

Each run of `lem land round` is an attempt with an id of its own, and its run file is
`OUTPUT.run-ATTEMPT`. The runner, as its first act, locks a new file of its own beside `OUTPUT`
(`fcntl.flock`) and links it to that name (`os.link`, which fails when the name is there): so the
run file is never there unlocked while the runner lives, and only one side ever makes it. The
command makes the same name exclusively when the runner did not claim it in time, so a runner
that agterm starts later (a launch put off while the display sleeps) finds it taken and ends,
and never meets a later attempt of the round. The system lets the lock go when the runner's
process ends, in any way, so a lock the command can take is a runner that is gone. No run file is
ever removed: one of an earlier attempt may be that attempt's claim.
"""

import fcntl
import os
import tempfile
from pathlib import Path

# The mode of a run file the command makes: its user's alone.
MODE = 0o600
# The command's own make of a run file: only when the name is not there.
EXCLUSIVE = os.O_CREAT | os.O_EXCL | os.O_WRONLY
# A try of the lock that does not wait.
TRY = fcntl.LOCK_EX | fcntl.LOCK_NB


def claimed(run_file: Path) -> int | None:
    """The runner's claim of `run_file`: the descriptor whose lock it holds for its whole life,
    or None when the name was there already, after its own file is gone again."""
    prefix = f"{run_file.name}."
    descriptor, own = tempfile.mkstemp(dir=run_file.parent, prefix=prefix)
    fcntl.flock(descriptor, fcntl.LOCK_EX)
    try:
        os.link(own, run_file)
    except FileExistsError:
        os.close(descriptor)
        return None
    finally:
        Path(own).unlink()
    return descriptor


def taken(run_file: Path) -> bool:
    """The command's claim of `run_file` at the start's limit: True when it made the name, so
    no runner ever runs this attempt; False when the runner made it first."""
    try:
        descriptor = os.open(run_file, EXCLUSIVE, MODE)
    except FileExistsError:
        return False
    os.close(descriptor)
    return True


def held(run_file: Path) -> bool:
    """Whether the runner of `run_file` still holds its lock; a lock the command can take, it
    lets go at once."""
    with run_file.open("rb") as stream:
        try:
            fcntl.flock(stream, TRY)
        except BlockingIOError:
            return True
        fcntl.flock(stream, fcntl.LOCK_UN)
    return False
