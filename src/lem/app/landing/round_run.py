"""`lem land round`: one review round, in a hidden overlay of the task's session or as before
(`docs/plans/2026-12-12-lem-shows-a-progress-bar.md`, task 2, both charts).

The command finds `revmux` on its own `PATH` first; with none, the round fails with exit 127, and
nothing opens or runs. It removes an old `OUTPUT.exit`, never a run file, and opens on the session
of `AGTERM_SESSION_ID` (the task's session, which the review agent's shell has) a hidden overlay
whose program is the runner: `LEM land round --here SLUG` with the command's own options, where
`LEM` is the `lem` that runs this command. An open that is `opened` or `unanswered` takes the
overlay's way, never the way as before, so a round never starts twice: the command waits for the
runner's claim, sends it the command's whole environment over a pipe, and waits for the round's
end (`round_wait.py`). Only an open that is `refused` takes the way as before: the command runs
the runner itself, in its own process with no terminal, and its result says why the row showed no
bar. Either way the result is read from the runner's record (`round_result.py`).
"""

import os
import secrets
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, cast

from lem.app import wiring
from lem.app.landing import round_pipe, round_runner, round_wait
from lem.app.landing.round_records import End, exit_of, options, read_end, run_of
from lem.app.landing.round_result import NOT_FOUND, Ended, Way, concluded
from lem.kernel import paths
from lem.ports.place import Place
from lem.ports.terminal_programs import Opened, OpenRefused

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.app.landing.round_records import Round
    from lem.ports.terminal_programs import Open, OpenUnanswered, TerminalPrograms

ADAPTER = "lem.adapters.terminal_agterm"
# The task's session, as agterm names it in each pane's environment.
SESSION = "AGTERM_SESSION_ID"
REVMUX = round_runner.REVMUX
NO_SESSION = f"{SESSION} is not set, so Lem knows no session of the task to open it on"
NOT_STARTED = "the round's runner did not start in the overlay"
# The prefix of the private folder of the environment's pipe.
PIPE_FOLDER = "lem-round-"


@dataclass(frozen=True, kw_only=True, slots=True)
class Given:
    """What the command runs with: its folder, its environment, the terminal's overlay, and the
    path of the `lem` that runs it."""

    folder: Path
    environ: Mapping[str, str]
    programs: TerminalPrograms
    lem: str


@dataclass(frozen=True, kw_only=True, slots=True)
class Attempt:
    """One run of the command: its id, and the pipe of its environment."""

    name: str
    pipe: Path


def programs_of(folder: Path, environ: Mapping[str, str]) -> TerminalPrograms:
    """The terminal's programs in an overlay, for a command that runs in `folder`."""
    place = Place(checkout=folder, home=paths.home(environ), environ=environ)
    return cast("TerminalPrograms", wiring.adapter(ADAPTER, place))


def run(called: Round, given: Given) -> Ended:
    """Run the round, in the overlay when agterm opens it, else as before; its result."""
    refused = before(called, given.environ)
    if refused is not None:
        return concluded(called, refused, Way())
    exit_of(called.output).unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(
        prefix=PIPE_FOLDER, ignore_cleanup_errors=True
    ) as folder:
        pipe = round_pipe.made(Path(folder))
        attempt = Attempt(name=secrets.token_hex(8), pipe=pipe)
        opened = opened_on(called, given, attempt)
        if isinstance(opened, OpenRefused):
            round_pipe.removed(attempt.pipe)
            return background(called, given, opened.why)
        return overlay(called, given, opened, attempt)


def before(called: Round, environ: Mapping[str, str]) -> End | None:
    """The end of a round that cannot run at all, before any overlay: no revmux on the `PATH`
    (exit 127), or no folder for its files; None when it can run."""
    if shutil.which(REVMUX, path=environ.get("PATH", "")) is None:
        return End(
            revmux=NOT_FOUND, failed=f"{REVMUX} is not on the PATH (exit {NOT_FOUND})"
        )
    folders = {str(path.parent) for path in (called.output, called.log)}
    missing = ", ".join(
        sorted(folder for folder in folders if not Path(folder).is_dir())
    )
    if missing:
        return End(failed=f"the folder of the round's files is not there: {missing}")
    return None


def opened_on(called: Round, given: Given, attempt: Attempt) -> Open:
    """The open of the runner, hidden in the overlay of the task's session; refused by Lem
    before the call when it knows no session or no `lem` to run."""
    session = given.environ.get(SESSION, "")
    if not session:
        return OpenRefused(why=NO_SESSION)
    if not os.access(given.lem, os.X_OK):
        return OpenRefused(why=f"Lem's command {given.lem} is not there to run")
    runner = (given.lem, "land", "round", "--here", called.slug, *options(called))
    claim = ("--attempt", attempt.name, "--environment", str(attempt.pipe))
    cwd = str(given.folder)
    return given.programs.run_hidden(session, (*runner, *claim), cwd)


def background(called: Round, given: Given, why: str) -> Ended:
    """The way as before: the runner in this process, with no terminal and no bar."""
    round_runner.ran(called, given.environ, None)
    end = read_end(exit_of(called.output))
    return concluded(called, end, Way(ran="background", no_bar=why))


def overlay(
    called: Round, given: Given, opened: Opened | OpenUnanswered, attempt: Attempt
) -> Ended:
    """The overlay's way: the runner's claim, the environment sent, and the round's end."""
    run_file = run_of(called.output, attempt.name)
    shown = opened.shown if isinstance(opened, Opened) else None
    way = Way(ran="overlay", shown=shown)
    if not round_wait.started(run_file):
        told = "" if isinstance(opened, Opened) else f": {opened.why}"
        return concluded(called, End(failed=f"{NOT_STARTED}{told}"), way)
    round_pipe.sent(attempt.pipe, given.environ, round_wait.START)
    round_pipe.removed(attempt.pipe)
    return concluded(called, round_wait.ended(called.output, run_file), way)
