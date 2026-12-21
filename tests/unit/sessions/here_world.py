"""A workspace for a here shape: a checkout whose command runs in the owner's own session of
agterm, `S-MINE`, with Claude Code in the pane the shape runs in, and the records `lem session
open SLUG --why here` writes, as raw lines (`docs/plans/2026-12-11-shape-here-or-new-session.md`,
tasks 1, 2 and 4).

The records are written as bytes, with no unit of the change, so that a test laid over the code
before the change reads them as that code reads its files and fails on what it does with them.
"""

from dataclasses import replace
from datetime import timedelta
from typing import TYPE_CHECKING, NamedTuple

import msgspec

from fakes.records import MOMENT
from lem.hooks import where
from lem.kernel import folders
from lem.ports.terminal import Pane
from unit.sessions.terminal import CALLER, LookingTerminal
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from fakes.harness import FakeHarness
    from lem.app.sessions.here import Here
    from lem.ports.terminal import Foreground, Side

SLUG = "auto-release-on-merge"
TALK = "talk-1"
# Claude Code as the owner started it by hand, and an idle shell.
CLAUDE: Foreground = ("/opt/homebrew/bin/claude",)
SHELL: Foreground = ()
WOKEN = MOMENT + timedelta(minutes=10)
GONE = MOMENT + timedelta(minutes=20)
# The stable token agterm gives the pane the shape runs in (`AGTERM_PANE_ID`), which the here
# open records.
SHAPED_PANE_ID = "4D8B2F61-3C7E-4A90-B5D2-7E1F0A6C9B38"


class Panes(NamedTuple):
    """The pane the shape runs in, and the program of his session's other pane."""

    shape: Side
    other: Foreground


def workspace(tmp_path: Path, panes: Panes, harness: FakeHarness | None = None) -> Here:
    """A checkout whose command runs in the owner's own session, `S-MINE`, with Claude Code in
    the pane of the shape and `panes.other` in the other one, beside another session of his in
    the same workspace of agterm, and the transcripts of `harness`; Lem's home is
    `config/lem`."""
    beside = Pane(id="S-NOTES", name="notes", workspace=CALLER.workspace)
    terminal = LookingTerminal(panes={CALLER.id: CALLER, beside.id: beside})
    left, right = (
        (CLAUDE, panes.other) if panes.shape == "left" else (panes.other, CLAUDE)
    )
    terminal.grounds[CALLER.id] = left
    terminal.splits[CALLER.id] = right
    here = here_of(tmp_path / "checkout", terminal, harness)
    return replace(here, home=tmp_path / "config" / "lem")


def shaped(here: Here, slug: str, pane: Side) -> None:
    """The records of a here open of `S-MINE` in `pane` at MOMENT, as raw lines: the file of the
    session in Lem's home, the line of his Claude Code session in `sessions.jsonl`, and the open
    act in `session-acts.jsonl` with the token `SHAPED_PANE_ID`, which the terminal holds in
    `pane`."""
    assert here.home is not None
    terminal = here.ports.terminal
    assert isinstance(terminal, LookingTerminal)
    terminal.slots[SHAPED_PANE_ID] = pane
    files = folders.home_marked(here.home) / "here"
    files.mkdir(exist_ok=True)
    (files / CALLER.id).write_bytes(b"")
    folder = here.folder(slug)
    line = {
        "v": 1,
        "at": MOMENT,
        "source": "startup",
        "claude": TALK,
        "transcript": "/claude/projects/-work/talk-1.jsonl",
        "pane": CALLER.id,
        "task": slug,
    }
    act = {
        "kind": "open",
        "at": MOMENT,
        "session": CALLER.id,
        "name": CALLER.name,
        "phase": "shape",
        "why": "here",
        "workspace": CALLER.workspace,
        "pane": pane,
        "pane_id": SHAPED_PANE_ID,
    }
    framed(folder / "sessions.jsonl", line)
    framed(folder / "session-acts.jsonl", act)


def framed(path: Path, line: Mapping[str, object]) -> None:
    """Append `line` to the file at `path` as a framed line: a line end, the JSON, a line end."""
    with path.open("ab") as written:
        written.write(b"\n" + msgspec.json.encode(line) + b"\n")


def hook_task(here: Here, pane: Side) -> str | None:
    """The task folder a hook of his session's pane `pane` finds, with no `LEM_TASK`."""
    assert here.home is not None
    environ = {
        "AGTERM_SESSION_ID": CALLER.id,
        "AGTERM_PANE": pane,
        "XDG_CONFIG_HOME": str(here.home.parent),
    }
    return where.task_folder({"cwd": str(here.where.checkout)}, environ)
