"""The command's waits on the round's runner in the overlay
(`docs/plans/2026-12-12-lem-shows-a-progress-bar.md`, task 2, its second chart).

First the start: the runner's claim, its attempt's run file, at most `START` seconds; at that
limit the command makes the run file itself, and when it does, the runner never started and never
will. Then the end: every `LOOK` seconds the command looks for `OUTPUT.exit`, and while that file
is not there, whether the runner still holds the lock on its run file. The runner writes
`OUTPUT.exit` before it ends, so when the lock is free the command looks for the file once more,
after that read of the lock, and only no file then is a runner gone with no end. agterm is not
read for the round's run at all: the exit agterm reports for the overlay, or a program the owner
opens there later, never stands in for the runner. The wait has no time limit of its own: a round
runs for minutes (the longest of 92, 25.3 minutes, `review-tool.md`).
"""

import time
from typing import TYPE_CHECKING

from lem.app.landing import round_claim
from lem.app.landing.round_records import End, exit_of, read_end

if TYPE_CHECKING:
    from pathlib import Path

# The longest wait for the runner's claim, in seconds: `agterm_ctl.TIMEOUT` once more, a guess.
START = 30.0
# The wait between two looks for the runner's claim, in seconds (a guess).
START_STEP = 0.2
# The wait between two looks for the round's end, in seconds (a guess; a round runs for minutes).
LOOK = 5.0


def started(run_file: Path) -> bool:
    """Whether the runner claimed the attempt: True once its run file is there; False when the
    command made it at the limit, so that no runner runs this attempt."""
    deadline = time.monotonic() + START
    while time.monotonic() < deadline:
        if run_file.exists():
            return True
        time.sleep(START_STEP)
    return not round_claim.taken(run_file)


def ended(output: Path, run_file: Path) -> End | None:
    """The round's end the runner wrote, once it is there; None when the runner is gone with no
    end."""
    exit_file = exit_of(output)
    while not exit_file.exists():
        if not round_claim.held(run_file):
            return read_end(exit_file) if exit_file.exists() else None
        time.sleep(LOOK)
    return read_end(exit_file)
