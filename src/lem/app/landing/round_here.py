"""The round's runner in the overlay of the task's session, `lem land round --here`
(`docs/plans/2026-12-12-lem-shows-a-progress-bar.md`, task 2).

Its first act is its attempt's claim (`round_claim.py`), before it opens any other file of the
round: a runner whose claim fails ends at once and touches no `OUTPUT`, `LOG` or `OUTPUT.exit`,
since the command, or another runner, has that attempt. Then it reads the command's environment
from the pipe (`round_pipe.py`); with no whole record, it writes a failed round and starts no
revmux. Then it runs the round (`round_runner.py`) with that environment, but for the names of the
overlay's own terminal, which keep the overlay's values, and with revmux's log lines on the
overlay's screen. It holds its claim's lock for its whole life: the system lets it go when the
process ends, in any way.
"""

import os
import sys
from typing import TYPE_CHECKING

from lem.app.landing import round_claim, round_pipe, round_runner, round_wait
from lem.app.landing.round_records import End, exit_of, run_of, written

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.app.landing.round_records import Round

# The names that describe the overlay's own terminal, which revmux draws its bar on: these keep
# the overlay's values, whatever the command's terminal was.
TERMINAL = ("TERM", "COLORTERM", "TERM_PROGRAM", "TERM_PROGRAM_VERSION", "TERMINFO")
# How long the runner waits for the command's environment after its claim, in seconds: the
# command's own bound on the runner's start, a guess.
BOUND = round_wait.START

type Environ = Mapping[str, str]


def merged(sent: Environ, own: Environ) -> dict[str, str]:
    """The command's environment `sent`, with the terminal's names of the overlay's own `own`."""
    kept = dict(sent)
    for name in TERMINAL:
        kept.pop(name, None)
        overlay = own.get(name)
        if overlay is not None:
            kept[name] = overlay
    return kept


def run(called: Round, attempt: str, pipe: Path) -> End | None:
    """Claim the attempt, read the environment, and run the round on this terminal; None when
    the attempt was claimed already, and nothing ran."""
    # The claim's descriptor is never closed: its lock goes only with the process.
    if round_claim.claimed(run_of(called.output, attempt)) is None:
        return None
    sent = round_pipe.received(pipe, BOUND)
    if isinstance(sent, str):
        end = End(
            failed=f"the round's runner did not get the command's environment: {sent}"
        )
        written(exit_of(called.output), end)
        return end
    screen = sys.stderr.buffer
    screen.write(
        f"lem: review round {called.run} of {called.slug}, revmux's log:\n".encode()
    )
    screen.flush()
    return round_runner.ran(called, merged(sent.variables, os.environ), screen)
