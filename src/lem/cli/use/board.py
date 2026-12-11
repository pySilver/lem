"""The board server after `lem use`: the function `lem serve ensure` calls (`board.ensure.ensure`),
in this process, never a second `lem` command that a guard could refuse (question 3 of the plan
talk of fresh-lem-after-each-merge).

`lem use` always runs in the installed app (`lem.launch`), so this `ensure` is the release's: it
keeps a server that runs, or starts one of the release. After `lem use main`, a server of the
release is not the install the switch names, and it hands its board over to the build of `main`
by its own look (`board/handover.py`). A checkout's `lem use` leaves the board as it is and says
so, since its own code is neither the release nor the build of `main`, and a server started
from it would serve a worktree's code.
"""

from typing import TYPE_CHECKING

from lem.board import ensure
from lem.kernel import paths

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.board.facts import Shown


def line(shown: Shown) -> str:
    """One line for the owner of what `ensure` did."""
    if not shown.running:
        return shown.said or "no board server runs"
    served = f"the board server serves at {shown.url}"
    return f"{served}: {shown.said}" if shown.said else served


def ensured(folder: Path, environ: Mapping[str, str]) -> str:
    """Run this process's own `ensure` for the workspace of `folder` when this process is the
    installed app, and say what it did."""
    if not (paths.PACKAGE / "data").is_dir():
        return (
            f"this lem runs from {paths.PACKAGE}, no installed release, so the board server "
            "stays as it is: the owner runs `lem serve ensure`"
        )
    return line(ensure.ensure(environ, folder))
