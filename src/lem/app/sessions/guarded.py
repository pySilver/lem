"""Whether a pane of a task still carries it, as `lem probe remove` asks before it removes a
probe (`app/tasks/probes_gone.py`; the plan live-sessions-take-a-new-release-without-a-stop,
question 8 of its plan talk).

A session that Lem opened for the task, whose task's newest session is another, has handed the
task over: the guard's restart opens a session beside a stopped one (`guard_steps.restart`), and
when its word to the old one fails, the old one lives on. Only the session that made a probe knows
what it holds, so the old pane removes no probe of the task: it would remove the probe of the
session that took the task over, by force (`probes_gone.by_git`). The check reads the task's
sessions' acts (`session-acts.jsonl`) and no record, so a removal still works where this release
cannot read the record; a pane outside agterm, or one Lem never opened for the task, is not
checked.
"""

from typing import TYPE_CHECKING

from lem.adapters.terminal_agterm import CALLERS
from lem.app.sessions import log
from lem.app.sessions.acts import Act, Open
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

# The refusal of a pane that handed its task over.
CODE = "handed-over"


def pane_of(environ: Mapping[str, str]) -> str | None:
    """The pane of agterm the command runs in, as the terminal reads its caller; None outside
    agterm."""
    named = (environ.get(name, "").strip() for name in CALLERS)
    return next((one for one in named if one), None)


def carrier(acts: tuple[Act, ...], pane: str | None) -> str | None:
    """The session that carries the task (`log.carrier`), by its name and id, when Lem opened
    the pane `pane` for the task and opened that newer one after it; None while the pane
    carries the task, or when none does."""
    newest = log.carrier(acts)
    if newest is None or log.same(newest.session, pane):
        return None
    opened = (act.session for act in acts if isinstance(act, Open))
    mine = any(log.same(session, pane) for session in opened)
    return f"`{newest.name}` ({newest.session})" if mine else None


def held_here(folder: Path, slug: str, pane: str | None) -> None:
    """Refused when the pane `pane` handed the task `slug`, whose folder is `folder`, over to
    another session, with the session that carries it now."""
    found = carrier(log.parsed(folder / log.ACTS), pane)
    if found is not None:
        raise Refusal(
            CODE,
            f"this session handed {slug} over already, and the task goes on in its session "
            f"{found}, whose probes these may be",
            f"remove no probe of {slug} here, and do nothing more for the task in this session",
        )
