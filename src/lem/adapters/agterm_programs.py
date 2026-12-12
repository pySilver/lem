"""A program in a session's overlay, opened hidden, for the `Terminal` port on agterm
(`terminal_agterm`): `session overlay open COMMAND --cwd CWD --target ID`, then `session overlay
hide --target ID` (agterm 0.46.1, read in `probe-overlay.md` of the task
lem-shows-a-progress-bar on 2026-12-12).

The open names no `--follow`, so the owner's selected session stays selected, and no `--block`,
so it answers at once. agterm runs COMMAND as a line of `/bin/sh` (`eval` of the text), so the
program's words go joined and quoted for that shell: a path with a space stays one word.

Before the open, Lem refuses with words of its own when the session shows any overlay (a page, a
program, a pane's overlay, shown or hidden), since `overlay hide` hides every overlay of a session
and would hide one of the owner's, and agterm itself opens a session's overlay beside a hidden
pane's; and when another Mac presents the session, where the overlay would open. The open's
answer decides the outcome: an exit other than 0 started nothing (`OpenRefused`, agterm's words);
no answer in `TIMEOUT`, or an answer Lem cannot read, may have started it (`OpenUnanswered`).
Both are hidden at once: the session showed no overlay before the open, so the hide reaches only
the program's. A hide that failed puts agterm's words in the outcome's `shown`, unless the tree
shows no overlay in sight: a program that ended at once, or an open that started nothing, leaves
none, and agterm then says `no overlay`.
"""

import shlex
import subprocess
from typing import TYPE_CHECKING

import msgspec

from lem.adapters.agterm_ctl import TIMEOUT, TOOL, said
from lem.adapters.agterm_pages import OVERLAY, AgtermPages
from lem.adapters.agterm_reply import error_of
from lem.adapters.agterm_sessions import JSON, SESSION, TARGET
from lem.hooks import agterm_process
from lem.ports.faults import Unanswered
from lem.ports.terminal_programs import Open, Opened, OpenRefused, OpenUnanswered

if TYPE_CHECKING:
    from lem.adapters.agterm_tree import Node

# The slot `hiddenOverlays` names for the session's own overlay, as against a pane's.
SESSION_SLOT = "session"
BUSY = (
    "the session already shows an overlay (a page, a program or a pane's), and the hide of a "
    "new one would hide it too"
)
ELSEWHERE = "another Mac presents the session, so the overlay would open on that Mac"


class Answer(msgspec.Struct, frozen=True, kw_only=True):
    """agterm's answer to `session overlay open --json`: whether it opened."""

    ok: bool


def busy(node: Node) -> bool:
    """Whether the session shows an overlay of any kind, shown or hidden."""
    return node.overlay or bool(
        node.hidden_overlays or node.pane_overlays or node.pages
    )


def in_sight(node: Node) -> bool:
    """Whether the session's own overlay is open and not hidden."""
    return node.overlay and SESSION_SLOT not in node.hidden_overlays


def opened_by(ran: subprocess.CompletedProcess[str]) -> Open:
    """The outcome of an open that answered: refused on an exit other than 0, unanswered on an
    answer that does not say it opened."""
    printed = ran.stdout.strip()
    if ran.returncode:
        told = error_of(printed) or (ran.stderr or printed).strip()
        return OpenRefused(why=told or f"overlay open exited {ran.returncode}")
    try:
        answer = msgspec.json.decode(printed, type=Answer)
    except msgspec.DecodeError:
        answer = Answer(ok=False)
    if answer.ok:
        return Opened()
    return OpenUnanswered(why=f"overlay open printed no answer Lem reads: {printed}")


class AgtermPrograms(AgtermPages):
    """A program in a session's overlay, opened hidden."""

    def run_hidden(self, session: str, program: tuple[str, ...], cwd: str) -> Open:
        """Run `program` in the folder `cwd` in the session's overlay, hidden at once."""
        try:
            node = self.node(session)
        except Unanswered as unanswered:
            return OpenRefused(why=unanswered.said)
        if busy(node):
            return OpenRefused(why=BUSY)
        if node.presenters is not None and node.presenters.presenter:
            return OpenRefused(why=ELSEWHERE)
        opened = self.open_program(node.id, program, cwd)
        if isinstance(opened, OpenRefused):
            return opened
        return msgspec.structs.replace(opened, shown=self.hidden(node.id))

    def open_program(self, target: str, program: tuple[str, ...], cwd: str) -> Open:
        """The open of `program` in the overlay of the session `target`, with no focus taken."""
        words = (SESSION, OVERLAY, "open", shlex.join(program), "--cwd", cwd)
        try:
            ran = agterm_process.run(
                self.environ,
                (*words, TARGET, target, JSON),
                window=True,
                stdin=None,
                timeout=TIMEOUT,
            )
        except FileNotFoundError:
            return OpenRefused(
                why=f"{TOOL} is not on the PATH: agterm's command line tool"
            )
        except subprocess.TimeoutExpired:
            return OpenUnanswered(why=f"overlay open gave no answer in {TIMEOUT} s")
        return opened_by(ran)

    def hidden(self, target: str) -> str | None:
        """Hide the overlay of the session `target`; agterm's words when it may stay in
        sight, else None."""
        try:
            said(self.environ, SESSION, OVERLAY, "hide", TARGET, target)
        except Unanswered as unanswered:
            return self.shown(target, unanswered.said)
        return None

    def shown(self, target: str, told: str) -> str | None:
        """agterm's words `told` on a hide that failed, None when the tree shows the overlay
        out of sight (gone, or hidden after all)."""
        try:
            node = self.node(target)
        except Unanswered:
            return told
        return told if in_sight(node) else None
