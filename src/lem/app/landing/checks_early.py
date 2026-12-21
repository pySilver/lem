"""The line `lem: SLUG early` that the checks' step of a fast task tells its session before it
waits at the gate, so that the early read and the draft of the page start while the checks run
(`model/landing/early.py`).

The line goes to the pane of the newest session that carries the task (`sessions/log.py:carrier`),
the pane its agent runs in now as one look at every open window of this Mac places it
(`seen.Seen.to`), as a wake does after its look (`sessions/waking.py:sent`), but with no session
opened and no wake act on record: a wake's why is a closed set that the release before reads. A
refusal of agterm, a session the look does not place, or a task with no session on record, ends
nothing: it is one line in `lem.log`, the run goes on, and that run has no early work, so the
review reads the whole change after the checks.
The log's module is loaded on that path only, as `store/count.py` loads it. A round that the board
server's run at the front of the merge line takes tells no line: no session works in it.
"""

import importlib
import os
import sys
from typing import TYPE_CHECKING

from lem.app.sessions import log, seen
from lem.kernel import folders
from lem.kernel.errors import Refusal
from lem.model.landing import early, front_round
from lem.ports.faults import Unanswered

if TYPE_CHECKING:
    from lem.app.landing import frame


def told_early(context: frame.Context) -> None:
    """Tell the session of a fast task the line of its early work; a refusal of agterm, or no
    session on record, is one line in `lem.log`. None in a round that the board server's run at
    the front of the merge line takes (`front_round.runs`): its checks start no early read and
    no draft builder in the session's pane."""
    if early.track(context.record) is not None:
        return
    if front_round.runs(context.record, context.world.rules.land):
        return
    slug = context.record.task.slug
    line = early.line(slug)
    try:
        sent(context, line)
    except (Unanswered, Refusal) as refused:
        noted(
            f"lem land checks {slug}: `{line}` reached no session, so this run has no "
            f"early work: {refused}"
        )


def sent(context: frame.Context, line: str) -> None:
    """Tell `line` to the pane of the newest session that carries the task; refused when none
    is on record, or the look places no pane of it."""
    slug = context.record.task.slug
    newest = log.carrier(log.read(context.folder))
    if newest is None:
        raise Refusal(
            "no-session",
            f"no session of {slug} is on record",
            "the review reads the whole change after the checks",
        )
    terminal = context.ports.terminal
    to = seen.look_at(terminal).to(newest)
    if to is None:
        raise Refusal(
            "unplaced",
            f"no window of this Mac shows a pane of the session {newest.session} of {slug} "
            "that holds its agent",
            "the review reads the whole change after the checks",
        )
    terminal.tell_pane(to, line)


def noted(said: str) -> None:
    """One line in `lem.log` of Lem's home folder, else on standard error."""
    logs = importlib.import_module("lem.kernel.logs")
    try:
        logs.noted(folders.home_for_writing(os.environ), said)
    except OSError, Refusal:
        sys.stderr.write(f"{said}\n")
