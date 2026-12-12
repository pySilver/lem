"""The session where the owner typed `/lem new` and answered `here`: the task's session while the
shape runs, and his own again after it (`docs/plans/2026-12-11-shape-here-or-new-session.md`,
task 1).

Its open is an open act of today's kind with `why: here` and the pane it runs in, on record as
the raw line `lem session open SLUG --why here` writes. Lem renames it neither at a hand-over nor
at the guard's restart, and its close puts the close on record at once and never closes the
terminal, whatever its `--why` and `--when-unselected` (criterion 4).
"""

from datetime import timedelta
from typing import TYPE_CHECKING, NamedTuple

import msgspec
import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.sessions import acts, closing, guard_steps, handing, log, opening
from unit.sessions.terminal import CALLER, LookingTerminal
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here

LATER = MOMENT + timedelta(minutes=30)
CLOSED_AT = MOMENT + timedelta(minutes=40)
# The session the hand-over opened for the next phase.
NEXT = "session-9"


class Row(NamedTuple):
    """A close of the here session: why, whether it waits until the owner left it, whether he
    looks at his session, and whether the shape handed over to a new session first."""

    why: closing.Why
    when_unselected: bool
    selected: bool
    handed_over: bool


def shaped_here(tmp_path: Path, *, selected: bool) -> tuple[Here, LookingTerminal]:
    """A task whose shape runs in the owner's own session, `S-MINE` in the left pane, as `lem
    session open SLUG --why here` puts it on record, as the raw line of its open act."""
    terminal = LookingTerminal(panes={CALLER.id: replace(CALLER, selected=selected)})
    here = here_of(tmp_path, terminal)
    made(here, status="building", lead="builder")
    opened = {
        "kind": "open",
        "at": MOMENT,
        "session": CALLER.id,
        "name": CALLER.name,
        "phase": "shape",
        "why": "here",
        "workspace": CALLER.workspace,
        "pane": "left",
    }
    (here.folder(SLUG) / log.ACTS).write_bytes(
        b"\n" + msgspec.json.encode(opened) + b"\n"
    )
    return here, terminal


def hand_over(here: Here) -> None:
    """The next phase's session opens, and the two places that rename a task's old session run
    on his: the hand-over's and the guard's restart's."""
    nxt = acts.Open(
        at=LATER, session=NEXT, name=SLUG, phase="build", why="handoff", workspace="W-1"
    )
    log.append(here.folder(SLUG), nxt)
    opened = opening.Opened(
        task=SLUG,
        session=NEXT,
        name=SLUG,
        phase="build",
        already=False,
        workspace="W-1",
    )
    handing.handed(here, opened, CALLER.id, "shape")
    guard_steps.tell_replaced(here, SLUG, CALLER.id)


def never_waits(seconds: float) -> None:
    """The pause of a close: one of a here session never waits for the owner to leave it."""
    message = f"the close waited {seconds} s for the owner to leave his own session"
    raise AssertionError(message)


@pytest.mark.parametrize(
    "row",
    [
        Row(why="handoff", when_unselected=True, selected=True, handed_over=True),
        Row(why="ended", when_unselected=True, selected=True, handed_over=False),
        Row(why="owner", when_unselected=False, selected=False, handed_over=False),
    ],
    ids=["the-hand-overs-close", "the-end-of-an-answered-shape", "the-owners-close"],
)
def test_lem_renames_and_closes_no_here_session_of_the_owner(
    tmp_path: Path, row: Row
) -> None:
    """Criterion 4: his session keeps its name through the hand-over and the guard's restart;
    its close is on record at once, the terminal keeps the session, the outcome says it stays,
    and the task's record carries the task in his session no more."""
    here, terminal = shaped_here(tmp_path, selected=row.selected)
    if row.handed_over:
        hand_over(here)
    assert terminal.panes[CALLER.id].name == CALLER.name
    asked = closing.Closing(
        slug=SLUG,
        session=CALLER.id,
        why=row.why,
        when_unselected=row.when_unselected,
        every=0.0,
    )
    outcome = closing.close_session(here, asked, never_waits, lambda: CLOSED_AT)
    assert CALLER.id in terminal.panes
    assert terminal.closed == []
    assert terminal.panes[CALLER.id].name == CALLER.name
    assert outcome.kept is True
    folder = here.folder(SLUG)
    mine = log.of_session(log.read(folder), CALLER.id)
    assert [act.why for act in mine if isinstance(act, acts.Close)] == [row.why]
    carrier = log.carrier(log.read(folder))
    assert carrier is None or not log.same(carrier.session, CALLER.id)
