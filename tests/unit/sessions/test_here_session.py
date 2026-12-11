"""The session where the owner typed `/lem new` and answered `here`: the task's session while the
shape runs, and his own again after it (`docs/plans/2026-12-11-shape-here-or-new-session.md`,
task 1).

Its open is an open act of today's kind with `why: here` and the pane it runs in. Lem renames
it neither at a hand-over nor at the guard's restart, and its close puts the close on record at
once and never closes the terminal, whatever its `--why` and `--when-unselected` (criterion 4).
Lem 0.4.29 reads that record and gives his session as the task's, and this release reads each
record 0.4.29 wrote (criterion 8, the two-release rule of AGENTS.md).
"""

import contextlib
from datetime import timedelta
from typing import TYPE_CHECKING, Literal, NamedTuple

import msgspec
import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.sessions import acts, closing, guard_steps, handing, log, opening
from lem.records.base import Moment, Tagged
from unit.sessions.terminal import CALLER, LookingTerminal
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here

LATER = MOMENT + timedelta(minutes=30)
CLOSED_AT = MOMENT + timedelta(minutes=40)
# The session the hand-over opened for the next phase.
NEXT = "session-9"


class OpenOf0429(Tagged, tag="open", frozen=True, kw_only=True):
    """`Open` of `app/sessions/acts.py` as Lem 0.4.29 reads it (v0.4.29)."""

    at: Moment
    session: str
    name: str
    phase: str
    why: str
    workspace: str | None = None
    after_end: bool = False


class CloseOf0429(Tagged, tag="close", frozen=True, kw_only=True):
    """`Close` of `app/sessions/acts.py` as Lem 0.4.29 reads it (v0.4.29)."""

    at: Moment
    session: str
    why: Literal["handoff", "ended", "owner"]


# The acts as Lem 0.4.29 reads them: its open and its close, which this change writes for a here
# session, and the other acts, which it does not change.
type ActOf0429 = (
    OpenOf0429 | CloseOf0429 | acts.Wake | acts.Stopped | acts.Worked | acts.Missed
)


class Row(NamedTuple):
    """A close of the here session: why, whether it waits until the owner left it, whether he
    looks at his session, and whether the shape handed over to a new session first."""

    why: closing.Why
    when_unselected: bool
    selected: bool
    handed_over: bool


def shaped_here(tmp_path: Path, *, selected: bool) -> tuple[Here, LookingTerminal]:
    """A task whose shape runs in the owner's own session, `S-MINE` in the left pane, as `lem
    session open SLUG --why here` puts it on record."""
    terminal = LookingTerminal(panes={CALLER.id: replace(CALLER, selected=selected)})
    here = here_of(tmp_path, terminal)
    made(here, status="building", lead="builder")
    log.append(
        here.folder(SLUG),
        acts.Open(
            at=MOMENT,
            session=CALLER.id,
            name=CALLER.name,
            phase="shape",
            why=acts.HERE,
            workspace=CALLER.workspace,
            pane="left",
        ),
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


def read_as_0429(folder: Path) -> tuple[list[bytes], list[ActOf0429]]:
    """The lines of the task's acts, and those Lem 0.4.29's `log.read` decodes."""
    lines = [
        raw for raw in (folder / log.ACTS).read_bytes().split(b"\n") if raw.strip()
    ]
    found: list[ActOf0429] = []
    for raw in lines:
        with contextlib.suppress(msgspec.DecodeError):
            found.append(msgspec.json.decode(raw, type=ActOf0429))
    return lines, found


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


def test_lem_0_4_29_reads_a_here_record_and_this_release_reads_what_0_4_29_wrote(
    tmp_path: Path,
) -> None:
    """Criterion 8: 0.4.29's newest open is the session where `/lem new` was typed, each key it
    reads is in the open this release writes, and every line of the shape, its close too, reads
    in 0.4.29; an open and a close that 0.4.29 wrote read here, and still carry their task."""
    here, _ = shaped_here(tmp_path, selected=False)
    folder = here.folder(SLUG)
    lines, old = read_as_0429(folder)
    assert msgspec.json.decode(lines[0], type=OpenOf0429) == OpenOf0429(
        at=MOMENT,
        session=CALLER.id,
        name=CALLER.name,
        phase="shape",
        why="here",
        workspace=CALLER.workspace,
    )
    opens = [act for act in old if isinstance(act, OpenOf0429)]
    assert opens[-1].session == CALLER.id
    asked = closing.Closing(
        slug=SLUG, session=CALLER.id, why="ended", when_unselected=True, every=0.0
    )
    closing.close_session(here, asked, never_waits, lambda: CLOSED_AT)
    lines, old = read_as_0429(folder)
    assert len(old) == len(lines) == 2
    assert [type(act) for act in old] == [OpenOf0429, CloseOf0429]
    written = made(here, "older-task", status="building", lead="builder").task.slug
    (here.folder(written) / log.ACTS).write_bytes(
        b'\n{"kind":"open","at":"2026-11-25T10:00:00Z","session":"S-OLD",'
        b'"name":"older-task","phase":"build","why":"new","workspace":"W-1"}\n'
        b'\n{"kind":"close","at":"2026-11-25T10:40:00Z","session":"S-OLD",'
        b'"why":"ended"}\n'
    )
    read = log.read(here.folder(written))
    assert [type(act) for act in read] == [acts.Open, acts.Close]
    carrier = log.carrier(read)
    assert carrier is not None
    assert carrier.session == "S-OLD"
