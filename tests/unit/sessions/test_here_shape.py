"""A task's shape that runs in the owner's own session, where he typed `/lem new` and answered
`here` (`docs/plans/2026-12-11-shape-here-or-new-session.md`, tasks 1 and 4).

While the shape runs, Lem's wake goes to the pane his shape runs in, the hooks of that pane find
the task and those of his other pane do not; when he closes his session, the task has no session
and the board's click opens one (criterion 5). The here open is on record as the raw lines `lem
session open SLUG --why here` writes (`here_world.shaped`).
"""

from typing import TYPE_CHECKING

import pytest

from lem.app.sessions import listing, log, waking
from lem.board.acts import going
from unit.sessions.here_world import (
    CLAUDE,
    GONE,
    SHELL,
    SLUG,
    WOKEN,
    Panes,
    hook_task,
    shaped,
    workspace,
)
from unit.sessions.terminal import CALLER, LookingTerminal
from unit.sessions.world import made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.terminal import Side


@pytest.mark.parametrize(
    "panes",
    [Panes(shape="right", other=SHELL), Panes(shape="left", other=CLAUDE)],
    ids=["a-shape-in-the-right-pane", "a-chat-of-his-in-the-other-pane"],
)
def test_a_here_shape_takes_wakes_and_hooks_in_its_own_pane_and_a_closed_one_reopens(
    tmp_path: Path, panes: Panes
) -> None:
    """Criterion 5: Lem's wake reaches the pane the shape runs in and opens no session; a hook
    of that pane finds the task, one of his other pane none; when he closes his session, `lem
    session list` gives it as gone and the board's click opens a new session in the shape."""
    here = workspace(tmp_path, panes)
    made(here, SLUG, status="shaping")
    shaped(here, SLUG, panes.shape)
    terminal = here.ports.terminal
    assert isinstance(terminal, LookingTerminal)
    woken = waking.wake(here, SLUG, "owner", None, WOKEN)
    assert (woken.woke, woken.session) == (True, CALLER.id)
    assert terminal.sent == [(CALLER.id, f"lem: {SLUG} owner", panes.shape)]
    assert terminal.openings == []
    other: Side = "left" if panes.shape == "right" else "right"
    assert hook_task(here, panes.shape) == str(here.folder(SLUG).resolve())
    assert hook_task(here, other) is None
    del terminal.panes[CALLER.id]
    entries = {one.task: one for one in listing.list_sessions(here, GONE)}
    assert entries[SLUG].live is False
    going.gone_to(here, SLUG, "local", GONE)
    assert len(terminal.openings) == 1
    newest = log.newest_open(log.read(here.folder(SLUG)))
    assert newest is not None
    assert (newest.why, newest.phase) == ("dead", "shape")
    assert not log.same(newest.session, CALLER.id)
