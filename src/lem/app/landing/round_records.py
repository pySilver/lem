"""One review round as `lem land round` runs it
(`docs/plans/2026-12-12-lem-shows-a-progress-bar.md`, task 2): the round as the command names it,
the words of revmux that the command builds from it, the round's end that its runner writes into
`OUTPUT.exit`, and the files beside `OUTPUT` that an attempt uses.

The round's end passes between the command and the runner it started, two processes of one
install, so it has no older form to read. It is written whole at once, a temporary file and then a
rename, so that a reader never finds a part of it: `{"revmux": N}` with revmux's own exit after
revmux ran, or `{"failed": WORDS}` when no exit of revmux exists (a file that did not open, a
revmux that did not start, an environment the runner did not read whole).
"""

import itertools
import os
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

if TYPE_CHECKING:
    from collections.abc import Iterable

# revmux's own flag that keeps its full screen off: its log lines go to standard error, and its
# bar to the controlling terminal (umputun/revmux#72).
NO_TUI = "--no-tui"
# The suffixes of the files beside `OUTPUT`: the round's end, and an attempt's run file.
EXIT = ".exit"
RUN = ".run-"


class Round(msgspec.Struct, frozen=True, kw_only=True):
    """The round the command names: the task, the run, its profile or its lenses, the worktree
    it reads, revmux's folder of rounds, and the files of its output and its log."""

    slug: str
    run: str
    profile: str | None = None
    lenses: str | None = None
    workdir: Path
    tasks_dir: Path
    output: Path
    log: Path


class End(msgspec.Struct, frozen=True, kw_only=True, omit_defaults=True):
    """The round's end as its runner wrote it: revmux's exit, or why no exit of revmux exists."""

    revmux: int | None = None
    failed: str | None = None


def routed(called: Round) -> tuple[str, str]:
    """The round's route as revmux's flag and its value: the profile, else the lenses."""
    if called.profile is not None:
        return ("--profile", called.profile)
    return ("--lenses", called.lenses or "")


def flat(pairs: Iterable[tuple[str, str]]) -> tuple[str, ...]:
    """Each flag of `pairs`, then its value."""
    return tuple(itertools.chain.from_iterable(pairs))


def shared(called: Round) -> tuple[tuple[str, str], ...]:
    """The flags that revmux and the runner both take: the run, its route, and the folders."""
    workdir = ("--workdir", str(called.workdir))
    return (
        ("--run", called.run),
        routed(called),
        workdir,
        ("--tasks-dir", str(called.tasks_dir)),
    )


def revmux_words(called: Round) -> tuple[str, ...]:
    """revmux's arguments for the round, built from the command's own options only, so the round
    it reads is the round it ran."""
    task = ("--task", called.slug)
    return (*flat((task, *shared(called))), NO_TUI)


def options(called: Round) -> tuple[str, ...]:
    """The command's own options, as the runner in the overlay takes them after its slug."""
    output = ("--output", str(called.output))
    files = (output, ("--log", str(called.log)))
    return flat((*shared(called), *files))


def exit_of(output: Path) -> Path:
    """The file of the round's end, `OUTPUT.exit`."""
    return output.with_name(f"{output.name}{EXIT}")


def run_of(output: Path, attempt: str) -> Path:
    """The run file of the attempt `attempt`, `OUTPUT.run-ATTEMPT`: its claim, and its lock."""
    return output.with_name(f"{output.name}{RUN}{attempt}")


def written(path: Path, end: End) -> None:
    """Write `end` into `path` whole at once: a temporary file beside it, then a rename."""
    prefix = f"{path.name}."
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=prefix)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(msgspec.json.encode(end))
    Path(temporary).replace(path)


def read_end(path: Path) -> End:
    """The round's end in `path`; one that does not read is a failed round, with why."""
    try:
        return msgspec.json.decode(path.read_bytes(), type=End)
    except (OSError, msgspec.DecodeError) as error:
        return End(failed=f"the round's end in {path} does not read: {error}")
