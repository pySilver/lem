"""`lem session open SLUG --why here`: the owner's own session, where he typed `/lem new` and
answered `here`, becomes the task's session for its shape
(`docs/plans/2026-12-11-shape-here-or-new-session.md`, tasks 2 and 4).

The open launches nothing: `lem session list`, which the board's rows read too, gives his session
for the task, and the Inbox finds his Claude Code session in the task's sessions; a second task
cannot take the same session (criterion 2). While the shape runs, Lem's wake goes to the pane his
shape runs in, the hooks of that pane find the task and those of his other pane do not; when he
closes his session, the task has no session and the board's click opens one (criterion 5).
"""

from dataclasses import replace
from datetime import timedelta
from typing import TYPE_CHECKING, NamedTuple

import msgspec
import pytest

from fakes.records import MOMENT
from lem.app.sessions import listing, log, opening_here, waking
from lem.board.acts import going
from lem.hooks import where
from lem.kernel.errors import Refusal
from lem.ports.terminal import Pane
from lem.store import sessions
from unit.sessions.terminal import CALLER, LookingTerminal
from unit.sessions.world import here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.ports.terminal import Foreground, Side

SLUG = "auto-release-on-merge"
OTHER = "export-notes"
TALK = "talk-1"
# Claude Code as the owner started it by hand, and an idle shell.
CLAUDE: Foreground = ("/opt/homebrew/bin/claude",)
SHELL: Foreground = ()
WOKEN = MOMENT + timedelta(minutes=10)
GONE = MOMENT + timedelta(minutes=20)


class Panes(NamedTuple):
    """The pane the shape runs in, and the program of his session's other pane."""

    shape: Side
    other: Foreground


def workspace(tmp_path: Path, panes: Panes) -> Here:
    """A checkout whose command runs in the owner's own session, `S-MINE`, with Claude Code in
    the pane of the shape and `panes.other` in the other one, beside another session of his in
    the same workspace of agterm; Lem's home is `config/lem`."""
    beside = Pane(id="S-NOTES", name="notes", workspace=CALLER.workspace)
    terminal = LookingTerminal(panes={CALLER.id: CALLER, beside.id: beside})
    left, right = (
        (CLAUDE, panes.other) if panes.shape == "left" else (panes.other, CLAUDE)
    )
    terminal.grounds[CALLER.id] = left
    terminal.splits[CALLER.id] = right
    here = here_of(tmp_path / "checkout", terminal)
    return replace(here, home=tmp_path / "config" / "lem")


def environ_of(tmp_path: Path, pane: Side) -> dict[str, str]:
    """His Claude Code session, with its transcript of a talk about releases, in `pane`."""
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
    }


def hook_task(here: Here, pane: Side) -> str | None:
    """The task folder a hook of his session's pane `pane` finds, with no `LEM_TASK`."""
    assert here.home is not None
    environ = {
        "AGTERM_SESSION_ID": CALLER.id,
        "AGTERM_PANE": pane,
        "XDG_CONFIG_HOME": str(here.home.parent),
    }
    return where.task_folder({"cwd": str(here.where.checkout)}, environ)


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
    opening_here.opened_here(here, SLUG, environ_of(tmp_path, panes.shape), MOMENT)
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
    carrier = log.carrier(log.read(here.folder(SLUG)))
    assert carrier is not None
    assert (carrier.why, carrier.phase) == ("dead", "shape")
    assert not log.same(carrier.session, CALLER.id)
