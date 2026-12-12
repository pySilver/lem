"""The git and uv calls of the move of Lem's own build of `main`, each with its time limit, and
the removal of a build's folder.

The move works in Lem's own clone in Lem's home folder (`hooks.switch`), never in a task's
repository, so it does not go through the `Git` port, whose calls each name a task's checkout,
and it runs uv, which no port names. A call that fails, or that reaches its time limit, is the
refusal `main-move` with git's or uv's own last words.
"""

import shutil
import subprocess
from typing import TYPE_CHECKING

from lem.kernel import fence
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path

type Words = Sequence[str]

CODE = "main-move"
FIX = (
    "the owner puts right what git's or uv's words name and runs `lem use main` again; until "
    "then Lem's build of main stays on the commit it had"
)
# The variables of the caller's environment that would aim a call at another repository,
# another environment or another package: git's own (`GIT_DIR` of a hook that runs the move),
# a virtual environment's, uv's project environment, and Python's own paths.
GITS = "GIT_"
DROPPED = frozenset(
    ("VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT", "PYTHONPATH", "PYTHONHOME")
)
# The last lines of a call's output that its refusal shows.
TAIL = 6
# The time limits of the calls, in seconds, guesses: a call of git on the clone alone, and one
# that reaches the network or builds an environment, with room for a slow network.
SHORT = 60.0
NETWORK = 600.0


def own(environ: Mapping[str, str]) -> dict[str, str]:
    """The environment of a call: the caller's, without `DROPPED` and git's own variables."""
    return {name: said for name, said in environ.items() if passed(name)}


def passed(name: str) -> bool:
    """Whether the variable `name` of the caller's environment reaches a call."""
    return name not in DROPPED and not name.startswith(GITS)


def ran(
    argv: Words, cwd: Path, environ: Mapping[str, str], limit: float = SHORT
) -> str:
    """Run `argv` in `cwd` with nothing on its input, and give its standard output, stripped;
    the refusal `main-move` when it cannot start, fails, or reaches `limit` seconds."""
    try:
        done = subprocess.run(
            list(argv),
            cwd=cwd,
            env=own(environ),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=limit,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise failed(argv, f"it did not end in {limit:.0f} seconds") from None
    except OSError as error:
        raise failed(argv, f"it could not start: {error}") from error
    if done.returncode:
        said = last_words(done.stdout + done.stderr)
        raise failed(argv, f"it ended with status {done.returncode}: {said}")
    return done.stdout.strip()


def last_words(output: str) -> str:
    """The last `TAIL` lines of `output` that hold anything, on one line."""
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    return " / ".join(lines[-TAIL:]) or "it said nothing"


def failed(argv: Words, why: str) -> Refusal:
    """The refusal of the call `argv` that failed for `why`."""
    words = " ".join(argv)
    return Refusal(CODE, f"Lem's build of main did not move: `{words}`: {why}", FIX)


def dropped(clone: Path, folder: Path, environ: Mapping[str, str]) -> None:
    """Remove the build folder `folder`, a worktree of `clone`: by git when git still knows
    it, else by hand, and then git forgets each worktree whose folder is gone."""
    fence.inside_test_root(folder)
    remove = ("git", "-C", str(clone), "worktree", "remove", "--force", str(folder))
    try:
        ran(remove, clone, environ)
    except Refusal:
        if folder.exists():
            shutil.rmtree(folder)
    ran(("git", "-C", str(clone), "worktree", "prune"), clone, environ)
