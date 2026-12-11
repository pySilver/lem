"""The board server after `lem use`: `lem serve ensure` of the install the switch names now.

For `main` that is the `lem` of the build `current` names, started as a process of its own, so
that the server it starts imports the build's code; its envelope is read back into one line.
For the release it is this process's own `ensure` when this process is the installed app; a
checkout's `lem use release` leaves the board as it is and says so, since its own code is no
release.
"""

import subprocess
from typing import TYPE_CHECKING

import msgspec

from lem.board import ensure
from lem.board.facts import Shown
from lem.hooks import switch
from lem.kernel import paths
from lem.kernel.envelope import Envelope

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

# The longest `lem serve ensure` of the build may take, in seconds: the start's own wait
# (`board.start.START_WAIT`, 30 s) and room for the build's first imports (a guess).
LIMIT = 90.0
# The variable `lem serve ensure` would read as the package to import.
IMPORTS = "PYTHONPATH"


def line(shown: Shown) -> str:
    """One line for the owner of what `lem serve ensure` printed."""
    if not shown.running:
        return shown.said or "no board server runs"
    served = f"the board server serves at {shown.url}"
    return f"{served}: {shown.said}" if shown.said else served


def of_main(build: str, folder: Path, environ: Mapping[str, str]) -> str:
    """Run `lem serve ensure` of the build `build` for the workspace of `folder`, and say what
    it printed."""
    command = switch.command(build, "lem")
    told = {name: word for name, word in environ.items() if name != IMPORTS}
    try:
        done = subprocess.run(
            [command, "serve", "ensure"],
            cwd=folder,
            env=told,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=LIMIT,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return f"`{command} serve ensure` did not end: {error}"
    return read(command, done.stdout)


def read(command: str, printed: bytes) -> str:
    """The line of the envelope `command serve ensure` printed."""
    try:
        envelope = msgspec.json.decode(printed, type=Envelope)
    except msgspec.DecodeError:
        return f"`{command} serve ensure` printed no envelope"
    if envelope.refusal is not None:
        why = envelope.refusal.why
        return f"`{command} serve ensure` refused: {why}"
    if envelope.fault is not None:
        fault = envelope.fault.line
        return f"`{command} serve ensure` failed: {fault}"
    if envelope.outcome is None:
        return f"`{command} serve ensure` said nothing of the board"
    return line(msgspec.json.decode(envelope.outcome, type=Shown))


def of_release(folder: Path, environ: Mapping[str, str]) -> str:
    """Run this process's own `ensure` when it is the installed app, and say what it did."""
    if not (paths.PACKAGE / "data").is_dir():
        return (
            f"this lem runs from {paths.PACKAGE}, no installed release, so the board server "
            "stays as it is: the owner runs `lem serve ensure` of the release"
        )
    return line(ensure.ensure(environ, folder))
