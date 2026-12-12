"""`lem session open SLUG --why here`: the owner's own session, where he typed `/lem new` and
answered `here`, becomes the task's session for its shape
(`docs/plans/2026-12-11-shape-here-or-new-session.md`, tasks 1 and 2).

The open launches nothing: `lem session list`, which the board's rows read too, gives his session
for the task, and the Inbox finds his Claude Code session in the task's sessions; a second task
cannot take the same session (criterion 2). Lem 0.4.29 reads the record the open writes and gives
his session as the task's, and this release reads each record 0.4.29 wrote (criterion 8, the
two-release rule of AGENTS.md). Each read of his session finds the pane of the shape where
agterm moved it, by the pane's stable token.
"""

import contextlib
from typing import TYPE_CHECKING, Literal

import msgspec
import pytest

from fakes.records import MOMENT
from lem.app.sessions import acts, closing, listing, log, opening_here, waking
from lem.kernel.errors import Refusal
from lem.records.base import Moment, Tagged
from lem.store import sessions
from unit.sessions.here_world import (
    CLAUDE,
    GONE,
    SHELL,
    SLUG,
    TALK,
    WOKEN,
    Panes,
    workspace,
)
from unit.sessions.terminal import CALLER, LookingTerminal
from unit.sessions.world import made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.terminal import Side

OTHER = "export-notes"
# The stable token agterm gives the pane of his shape (`AGTERM_PANE_ID`).
SHAPE_PANE = "7F3A9C2E-0B1D-4E8F-9A6C-5D2B1E0F4A37"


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


def environ_of(tmp_path: Path, pane: Side) -> dict[str, str]:
    """His Claude Code session, with its transcript of a talk about releases, in `pane`, whose
    stable token is SHAPE_PANE."""
    config = tmp_path / "claude"
    folder = config / "projects" / "-work"
    folder.mkdir(parents=True)
    prompt = {
        "type": "user",
        "timestamp": "2026-11-25T09:50:00Z",
        "origin": {"kind": "human"},
        "message": {"role": "user", "content": "how do the releases go?"},
    }
    (folder / f"{TALK}.jsonl").write_bytes(msgspec.json.encode(prompt) + b"\n")
    return {
        "CLAUDE_CODE_SESSION_ID": TALK,
        "CLAUDE_CONFIG_DIR": str(config),
        "AGTERM_PANE": pane,
        "AGTERM_PANE_ID": SHAPE_PANE,
    }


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


def test_the_owners_session_is_the_tasks_session_for_its_shape(tmp_path: Path) -> None:
    """Criterion 2: the open launches no session; `lem session list` gives his session for the
    task, the Inbox's line names his Claude Code session at the open's moment, and his session
    cannot take a second task's shape."""
    here = workspace(tmp_path, Panes(shape="left", other=SHELL))
    made(here, SLUG, status="shaping")
    made(here, OTHER, status="shaping")
    environ = environ_of(tmp_path, "left")
    opened = opening_here.opened_here(here, SLUG, environ, MOMENT)
    terminal = here.ports.terminal
    assert isinstance(terminal, LookingTerminal)
    assert terminal.openings == []
    assert opened.session == CALLER.id
    entries = {one.task: one for one in listing.list_sessions(here, WOKEN)}
    assert (entries[SLUG].session, entries[SLUG].opened_in) == (CALLER.id, "shape")
    lines = sessions.read(here.folder(SLUG))
    assert [(one.claude, one.pane, one.at, one.source) for one in lines] == [
        (TALK, CALLER.id, MOMENT, "startup")
    ]
    with pytest.raises(Refusal) as second:
        opening_here.opened_here(here, OTHER, environ, WOKEN)
    assert second.value.code == "task-session"
    assert log.read(here.folder(OTHER)) == ()
    assert sessions.read(here.folder(OTHER)) == ()


def test_lem_0_4_29_reads_a_here_record_and_this_release_reads_what_0_4_29_wrote(
    tmp_path: Path,
) -> None:
    """Criterion 8: 0.4.29's newest open of the record the here open writes is the session
    where `/lem new` was typed, each key it reads is in that open, and every line of the shape,
    its close too, reads in 0.4.29; an open and a close that 0.4.29 wrote read here, and still
    carry their task."""
    here = workspace(tmp_path, Panes(shape="left", other=SHELL))
    made(here, SLUG, status="shaping")
    opening_here.opened_here(here, SLUG, environ_of(tmp_path, "left"), MOMENT)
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
    closing.close_session(here, asked, never_waits, lambda: GONE)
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


@pytest.mark.parametrize(
    "split",
    [False, True],
    ids=["his-left-shell-exits-and-agterm-promotes-the-shape", "he-swaps-the-panes"],
)
def test_a_shape_typed_in_the_right_pane_is_read_where_agterm_moves_its_terminal(
    tmp_path: Path, *, split: bool
) -> None:
    """The shape runs in the right pane; agterm then moves its terminal to the left one, as it
    does when the left pane's shell exits or at a swap. `lem session list` still gives his
    session live with its agent, and Lem's wake reaches the shape's pane and opens no session."""
    here = workspace(tmp_path, Panes(shape="right", other=SHELL))
    made(here, SLUG, status="shaping")
    opening_here.opened_here(here, SLUG, environ_of(tmp_path, "right"), MOMENT)
    terminal = here.ports.terminal
    assert isinstance(terminal, LookingTerminal)
    terminal.grounds[CALLER.id] = CLAUDE
    terminal.slots[SHAPE_PANE] = "left"
    if split:
        terminal.splits[CALLER.id] = SHELL
    else:
        del terminal.splits[CALLER.id]
    entries = {one.task: one for one in listing.list_sessions(here, WOKEN)}
    assert (entries[SLUG].live, entries[SLUG].agent) == (True, True)
    woken = waking.wake(here, SLUG, "owner", None, WOKEN)
    assert (woken.woke, woken.session) == (True, CALLER.id)
    assert terminal.sent == [(CALLER.id, f"lem: {SLUG} owner", "left")]
    assert terminal.openings == []
