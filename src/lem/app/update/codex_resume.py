"""What the end of an update says of a Codex conversation that was open during it, from the
steps of its record (`record.py`), for `lem update` and the board's Update panel alike.

Codex 0.179.0 removes the folder of the plugin it replaces, while a running conversation keeps
its hooks' old root, so each of its turns fails until it is opened again. The advice comes only
when the step `codex plugin add lem@lem` ran, done or failed: a failed one may have removed the
old folder already. The commands are the two that `codex resume --help` of 0.179.0 lists.
"""

from typing import TYPE_CHECKING

from lem.hooks import versions
from lem.model.update.codex_plan import CODEX

if TYPE_CHECKING:
    from lem.app.update.record import Run

RAN = frozenset(("done", "failed"))
SYMPTOM = '"Hook failed" and "No such file or directory (os error 2)"'
REMOVED = (
    "Codex removed the folder of Lem's old plugin, and a Codex conversation that was open "
    f"during the update still runs its hooks from there: each of its turns shows {SYMPTOM}."
)
MAY_HAVE = (
    "Codex may have removed the folder of Lem's old plugin, and a Codex conversation that was "
    f"open during the update may then show {SYMPTOM} at each of its turns. The owner brings "
    "Lem in Codex right first, by the failed step's words or with lem update again."
)
FIX = (
    "The fix: the owner quits that conversation, then runs `codex resume` in the folder where "
    "it was started, which lists the conversations of that folder, or `codex resume --last` "
    "for the newest one."
)
KEPT = "`codex resume` opens a recorded conversation again, so the quit loses no conversation."


def reinstall(target: str) -> str:
    """The command of the step that installs Lem in Codex again, the last of its update."""
    return versions.codex_update(target).rsplit(" && ", 1)[-1]


def advice(run: Run) -> tuple[str, ...]:
    """The advice's lines for the run `run`: none when its step `codex plugin add lem@lem`
    did not run, else the symptom, for a failed step the install first, and the fix."""
    command = reinstall(run.target or "")
    step = next(
        (one for one in run.steps if one.name == CODEX and one.command == command),
        None,
    )
    if step is None or step.state not in RAN:
        return ()
    first = REMOVED if step.state == "done" else MAY_HAVE
    return (first, FIX, KEPT)
