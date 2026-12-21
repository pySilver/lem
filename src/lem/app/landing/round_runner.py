"""The runner of one review round, which both ways of `lem land round` run: in the overlay of the
task's session, and in the command's own process when agterm did not open that overlay.

It opens `OUTPUT` and `LOG` for writing itself, starts revmux by its absolute path with its
standard output into `OUTPUT` and its standard error read line by line into `LOG` (and onto the
terminal `screen`, the overlay's, when there is one), waits for it, and only then writes the
round's end into `OUTPUT.exit`. No shell stands between the runner and revmux, so a redirection
that failed can never pass for revmux's exit 1, a round with findings (`/bin/sh -c 'true >
/dev/null/not-a-directory; echo "$?"'` prints 1). revmux keeps the controlling terminal of the
runner: under `--no-tui` it sends its bar there (umputun/revmux#72), which reaches the session's
row in the overlay, and goes nowhere in the background.
"""

import contextlib
import shutil
import subprocess
from typing import IO, TYPE_CHECKING

from lem.app.landing.round_records import End, exit_of, revmux_words, written

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path

    from lem.app.landing.round_records import Round

REVMUX = "revmux"

type Environ = Mapping[str, str]
# The overlay's terminal, which revmux's log lines go onto too; None in the background.
type Screen = IO[bytes] | None


def ran(called: Round, environ: Environ, screen: Screen) -> End:
    """Run the round with the environment `environ`, write its end into `OUTPUT.exit`, and give
    that end."""
    end = finished(called, environ, screen)
    written(exit_of(called.output), end)
    return end


def finished(called: Round, environ: Environ, screen: Screen) -> End:
    """The round's end: revmux's exit once it ran, or why it did not run."""
    program = shutil.which(REVMUX, path=environ.get("PATH", ""))
    if program is None:
        return End(failed=f"{REVMUX} is not on the PATH of the round's runner")
    with contextlib.ExitStack() as files:
        streams = opened(files, (called.output, called.log))
        if isinstance(streams, str):
            return End(failed=streams)
        output, *copies = streams
        if screen is not None:
            copies.append(screen)
        return waited((program, *revmux_words(called)), environ, output, copies)


def opened(
    files: contextlib.ExitStack, targets: tuple[Path, ...]
) -> list[IO[bytes]] | str:
    """Each of `targets` opened for writing, held by `files`; why when one did not open."""
    try:
        return [files.enter_context(target.open("wb")) for target in targets]
    except OSError as error:
        return f"the round's output or log did not open: {error}"


def waited(
    words: tuple[str, ...],
    environ: Mapping[str, str],
    output: IO[bytes],
    copies: Sequence[IO[bytes]],
) -> End:
    """Start revmux with `words`, copy its standard error into each of `copies` as it comes,
    and give its exit once it ended."""
    # Keep LEM_TASK for the guards, but give no reviewer the task's private handoff. LEM_REVIEW
    # also marks the reviewer's session line as a child's, which only the reply's rule of an
    # open of the release before reads (`hooks/session.py:child_of`).
    review = {**environ, "LEM_REVIEW": "1"}
    try:
        process = subprocess.Popen(
            words, stdout=output, stderr=subprocess.PIPE, env=review
        )
    except OSError as error:
        return End(failed=f"{REVMUX} did not start: {error}")
    with process:
        if process.stderr is not None:
            copied(process.stderr, copies)
        return End(revmux=process.wait())


def copied(stream: IO[bytes], copies: Sequence[IO[bytes]]) -> None:
    """Copy each line of `stream` into each of `copies`, each at once, until it ends."""
    for line in iter(stream.readline, b""):
        for copy in copies:
            copy.write(line)
            copy.flush()
