"""The line after Click's usage error in a task's session whose texts are of an older commit of
`main` (the plan fresh-lem-after-each-merge, task 2).

No word of a Lem before is kept (`docs/rulings/rulings.md`), so a live session whose stage texts
came from an older commit can call a command or an option that a merge removed since, and Click
ends it with exit 2. On a Mac that runs Lem's own build of `main`, in a task's session
(`LEM_TASK`) whose `LEM_PLUGIN_COMMIT`, the commit its launch line named, is not the running
build's, the usage error gets one more line on standard error: the session's texts are of the
older commit, and the task goes on in a fresh session of the same phase, with the steps of
`version_guard.STEPS`. The exit stays 2, and a session of the running commit, or one with no
`LEM_PLUGIN_COMMIT`, gets Click's error alone. Read only on a usage error.
"""

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from lem.cli import version_guard
from lem.hooks import switch, where
from lem.kernel import paths
from lem.kernel.errors import Fault, Refusal
from lem.launch import repo_of

if TYPE_CHECKING:
    from collections.abc import Mapping

# The commit a task's session started on, from its launch line.
STARTED = "LEM_PLUGIN_COMMIT"
# The close of the hand-over when the task's files do not read, as `version_guard.fix` says it.
CLOSE = "the `close` that step 4 gives"
# The phase of the hand-over when the task's files do not read.
PHASE = "PHASE"
# The length of a commit in the line.
SHORT = 9
LINE = (
    "lem: the texts of this session are of the older commit {older}, and Lem runs its build of "
    "main at {newer}, where a command or an option of those texts may be gone; {steps}"
)


def one_commit(one: str, other: str) -> bool:
    """Whether the two names are of one commit: one is the start of the other, so that a
    short name and a full one match."""
    return one.startswith(other) or other.startswith(one)


def line(argv: list[str], environ: Mapping[str, str]) -> str | None:
    """The line for a usage error of `argv` in a task's session of an older commit than the
    running build of `main`; None everywhere else."""
    slug = where.slug_of(environ)
    started = environ.get(STARTED, "").strip()
    if slug is None or not started:
        return None
    running = switch.build_of(str(paths.root()), environ)
    if running is None or one_commit(started, running):
        return None
    return LINE.format(
        older=started[:SHORT],
        newer=running[:SHORT],
        steps=hand_over(argv, slug, environ),
    )


def hand_over(argv: list[str], slug: str, environ: Mapping[str, str]) -> str:
    """The steps of the hand-over to a fresh session of the task `slug`, with its phase when
    its files read (`version_guard.fix`)."""
    named = repo_of(argv)
    start = Path.cwd() if named is None else Path(named)
    try:
        return version_guard.fix(start, slug, environ)
    except Refusal, Fault, OSError:
        return version_guard.steps_of(slug, PHASE, CLOSE, unread=False)


def said(argv: list[str], environ: Mapping[str, str]) -> None:
    """Write the line on standard error when it is due; a failure to tell writes nothing, so
    that the usage error stays Click's own."""
    try:
        found = line(argv, environ)
    except Refusal, Fault, OSError:
        return
    if found is not None:
        sys.stderr.write(f"{found}\n")
