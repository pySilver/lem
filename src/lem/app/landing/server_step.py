"""`lem serve take SLUG`: the one fixed step of a landing that the board server takes, in a
process of its own that the server starts and does not wait for (`board/duties/landing.py`).

It looks as `lem land next` does, after a fetch of origin, and when the due step is a start, a
base or the checks that the rule gives the server (`model/landing/taker.py`, `fixed.py`), it
runs that step's own command in this process: `lem land start`, `base` or `checks`, with the same
step lock, task lock, gate and records as a session's run of it. So a session that runs the same
step at the same moment is refused `step-held`, or finds it done (`not-due`); the lock names the
server as its holder, so that a session's hand-over does not wait for it
(`app/sessions/hand_checks.py`). Any other due step it leaves as it is, and prints what `lem land
next` prints. A refusal of the step is the step's own, with what it writes on the record; this
process repairs nothing and tries nothing again.
"""

from functools import partial
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.landing import base, checks_step, start, step_release
from lem.app.landing import next as next_step
from lem.model.landing import taker
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.kernel.envelope import Envelope

type Run = Callable[[Path, str], Envelope]
# Each step the server takes, with the command that runs it.
RUNS: MappingProxyType[str, Run] = MappingProxyType(
    {
        "start": partial(start.run, conflicting=False, server=True),
        "base": partial(base.run, server=True),
        "checks": partial(checks_step.run, server=True),
    }
)


def run(folder: Path, slug: str) -> Envelope:
    """Take the task's due start, base or checks when the server takes it; else say the due
    step."""
    workspace = places.workspace(folder)
    record = step_release.observed(workspace.state, slug)
    due, squash = next_step.due_with(workspace, record)
    found = RUNS.get(due.step) if due.actor == taker.SERVER else None
    if found is None:
        return next_step.said(record, due, squash=squash)
    return found(folder, slug)
