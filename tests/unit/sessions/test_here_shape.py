"""A task's shape that runs in the owner's own session, where he typed `/lem new` and answered
`here` (`docs/plans/2026-12-11-shape-here-or-new-session.md`, tasks 1 and 4).

While the shape runs, Lem's wake goes to the pane his shape runs in, the hooks of that pane find
the task and those of his other pane do not; when he closes his session, the task has no session
and the board's click opens one (criterion 5). The board server's wait for the plan limit wakes
that pane too, and never his session once the shape let it go. The here open is on record as the
raw lines `lem session open SLUG --why here` writes (`here_world.shaped`).
"""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest

from fakes.records import MOMENT
from lem.app.sessions import acts, limit_step, listing, log, waking
from lem.board.acts import going
from lem.model.owner import limit_record
from lem.ports.harness import Limit, Signs, Transcript
from unit.sessions.harness import SigningHarness
from unit.sessions.here_world import (
    CLAUDE,
    GONE,
    SHELL,
    SLUG,
    TALK,
    WOKEN,
    Panes,
    framed,
    hook_task,
    shaped,
    workspace,
)
from unit.sessions.terminal import CALLER, LookingTerminal
from unit.sessions.world import made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.terminal import Side

# The 429 his Claude Code met in his session, and the transcript of that session.
LIMITED = MOMENT + timedelta(minutes=30)
TRANSCRIPT = "/claude/projects/-work/talk-1.jsonl"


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


@pytest.mark.parametrize(
    ("panes", "closed", "sent"),
    [
        (
            Panes(shape="right", other=SHELL),
            None,
            [(CALLER.id, f"lem: {SLUG} limit", "right")],
        ),
        (Panes(shape="left", other=SHELL), "ended", []),
    ],
    ids=["a-shape-in-the-right-pane", "his-own-work-after-the-shape-let-it-go"],
)
def test_the_plan_limit_wait_wakes_a_here_shape_in_its_pane_and_never_a_session_it_let_go(
    tmp_path: Path, panes: Panes, closed: str | None, sent: list[tuple[str, str, Side]]
) -> None:
    """The board server's wait for the plan limit sends its line to the pane a here shape runs
    in, with a `tried` act in the task's acts (criterion 5); once the shape let his session go
    (a close of it, why `closed`, on record), his own work there that meets the limit gets no
    line and leaves no act of the task."""
    harness = SigningHarness(
        by_task={SLUG: (Transcript(path=TRANSCRIPT, claude=TALK),)},
        signs_of={
            TRANSCRIPT: Signs(
                sign=LIMITED, turn="ended", ended=LIMITED, limit=Limit(at=LIMITED)
            )
        },
    )
    here = workspace(tmp_path, panes, harness)
    made(here, SLUG, status="shaping")
    shaped(here, SLUG, panes.shape)
    folder = here.folder(SLUG)
    if closed is not None:
        close = {"kind": "close", "at": WOKEN, "session": CALLER.id, "why": closed}
        framed(folder / "session-acts.jsonl", close)
    assert here.home is not None
    said: list[str] = []
    limit_step.stepped(
        limit_step.Ground(
            home=here.home,
            heres=(here,),
            kept=frozenset(),
            claude=tmp_path / "claude",
            now=LIMITED + limit_record.EVERY,
            say=said.append,
        )
    )
    terminal = here.ports.terminal
    assert isinstance(terminal, LookingTerminal)
    assert terminal.sent == sent
    tried = [act for act in log.read(folder) if isinstance(act, acts.Tried)]
    assert len(tried) == len(sent)
