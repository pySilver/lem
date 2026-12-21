"""The line of a task's `sessions.jsonl` that the owner's Inbox reply reaches: the task's own
session, by the rule its open says (`acts.Open.launch`), among the lines of the task at or after
that open that name an agent's session and are no `fork`.

An open of the launch (true): the newest line with the launch mark (`SessionLine.launch`) in the
open's agterm session, as the hook hides the mark from a probe, an expert, a reviewer or a worker;
while no line there has the key, an older hook wrote them, and the release before's rule holds.
A here open (false): its first line in the owner's pane, then a line of the same id, a `clear`
there, or a `resume` there of an id that was the line earlier in the open. An open of the release
before (None): its first line in its pane that is no child, then its id, or there a `clear`, a
`resume` or a `startup` of no child (`restarted`). A fork starts a thread the reply does not wake.
The hook writes a line's moment in whole seconds, so the open's moment is cut to them.

The Inbox (`addons/inbox/live.py:session_of`) sends a reply to this line's session, and `lem
session list` names its agent and its id (`listing.entry`), so that the two name one session.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log
from lem.store import sessions

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.records.sessions import SessionLine

# The sources of a line that restart the agent in its own pane with a session of another id.
RESTARTS = ("clear", "resume")


def reached(
    folder: Path,
    slug: str,
    since: datetime,
    pane: str | None,
    *,
    launch: bool | None,
) -> SessionLine | None:
    """The line of the task `slug` in the task folder `folder` that a reply reaches, by the open
    of the moment `since` in the agterm session `pane` (any pane when None) whose rule is
    `launch`; None when no line of the task is that one."""
    return chosen(since_open(sessions.read(folder), slug, since), pane, launch=launch)


def chosen(
    lines: list[SessionLine], pane: str | None, *, launch: bool | None
) -> SessionLine | None:
    """The line of `lines`, an open's own (`since_open`), that a reply reaches by the open's
    rule `launch` in the agterm session `pane`."""
    if launch and keyed(lines, pane):
        return marked(lines, pane)
    if launch is False:
        return here_line(lines, pane)
    return before(lines, pane)


def marked(lines: list[SessionLine], pane: str | None) -> SessionLine | None:
    """The newest of `lines` whose start saw the launch mark, in the agterm session `pane`."""
    return next(
        (line for line in reversed(lines) if line.launch and opens(line, pane)), None
    )


def keyed(lines: list[SessionLine], pane: str | None) -> bool:
    """Whether a hook of this release wrote one of `lines` in the agterm session `pane`: it has
    the key `launch`, false too. A plugin of the release before writes none, also under a launch
    with the mark, and then the open's lines take the rule of the release before (`before`)."""
    return any(line.launch is not None for line in lines if opens(line, pane))


def here_line(lines: list[SessionLine], pane: str | None) -> SessionLine | None:
    """The line of a here open: its first line of `lines` in the owner's pane `pane`, then the
    newest of its own after it (`followed`)."""
    for at, line in enumerate(lines):
        if opens(line, pane):
            return own_of(line, lines[at + 1 :])
    return None


def before(lines: list[SessionLine], pane: str | None) -> SessionLine | None:
    """The line of an open of the release before, or of a marked one that an older hook wrote:
    its first line of `lines` in the agterm session `pane` that is no child, so that a reviewer or
    a worker with `child: true` is never the first when the lead's first line is lost (a keyless
    one still is, as on main), then the newest after it that `restarted` takes (`restarts_of`)."""
    for at, line in enumerate(lines):
        if opens(line, pane) and not line.child:
            return restarts_of(line, lines[at + 1 :])
    return None


def restarts_of(start: SessionLine, later: list[SessionLine]) -> SessionLine:
    """The newest line of `later`, the lines after the open's first line `start`, that follows
    it by `restarted` in the agterm session of `start`; `start` when none does."""
    own = start
    for line in later:
        if restarted(own, line, start.pane):
            own = line
    return own


def restarted(own: SessionLine, line: SessionLine, pane: str | None) -> bool:
    """Whether `line` follows `own` in an open of the release before: the same id, or in `pane` a
    `clear`, a `resume` (of any id, a probe's own too, as on main) or a `startup` of no child
    (`child` false); never a child or a fork. A `startup` of no `child` key, an older hook's,
    counts only by its id: its fields cannot tell agterm's re-run from a reviewer or a probe."""
    if line.source == "fork" or line.child:
        return False
    if line.session_id == own.session_id:
        return True
    if not log.same(line.pane, pane):
        return False
    if line.source in RESTARTS:
        return True
    return line.source == "startup" and line.child is False


def own_of(first: SessionLine, later: list[SessionLine]) -> SessionLine:
    """The newest line of the here open's session whose first line is `first`, among the lines
    `later` written after it."""
    own = first
    owned = {first.session_id}
    for line in later:
        if followed(own, line, first.pane, owned):
            own = line
            owned.add(line.session_id)
    return own


def since_open(
    lines: tuple[SessionLine, ...], slug: str, since: datetime
) -> list[SessionLine]:
    """The lines of `lines` of the task `slug` that name an agent's session, from the second of
    `since` on, in the order they were written."""
    start = since.replace(microsecond=0)
    return [
        line
        for line in lines
        if line.task == slug and line.session_id and line.at >= start
    ]


def opens(line: SessionLine, pane: str | None) -> bool:
    """Whether `line` is no fork and of the agterm session `pane` (any when None)."""
    if line.source == "fork":
        return False
    return pane is None or log.same(line.pane, pane)


def followed(
    own: SessionLine, line: SessionLine, pane: str | None, owned: set[str]
) -> bool:
    """Whether `line` is the here open's session after its line `own`: the same agent session,
    or in the owner's pane `pane` a `clear`, or a `resume` of an id in `owned`, the ids that were
    the line earlier in the open; never a fork, nor a `startup` of another id."""
    if line.source == "fork":
        return False
    if line.session_id == own.session_id:
        return True
    if not log.same(line.pane, pane):
        return False
    return line.source == "clear" or (
        line.source == "resume" and line.session_id in owned
    )
