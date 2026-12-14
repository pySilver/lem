"""Which commands answer in a task's session whose plugin folder an update removed
(`cli/plugin_gone.py`): the root words, the commands of the hand-over for the session's own task
in its own checkout, and the close of the caller's own pane.

Each command of the hand-over is read with its own Click command's parser (`make_context` with
`resilient_parsing=True`, which runs no callback and fails on no missing word), so an option
before the slug (`lem session next --same A`) reads as the command reads it, and a repeated
`--session` gives the value Click gives the command, the last. A command answers only when its
slug is `LEM_TASK`'s and the repository it acts in, the root's `--repo` else the working folder as
`cli/place.py:folder` resolves it, has the main checkout of the session's own folder (Claude
Code's project, else the working folder): `lem probe remove other`, `lem session next other
--same` and `lem --repo /other probe remove A` refuse. A word Click does not know in the command
reads as no command of the hand-over.
"""

import importlib
import os
from pathlib import Path
from typing import TYPE_CHECKING

import click

from lem.hooks import where
from lem.launch import repo_of, words_of

if TYPE_CHECKING:
    from collections.abc import Mapping

# The commands that answer whatever the session's hooks: they show, report on, remove or switch
# Lem, and touch no task.
ROOT_WORDS = frozenset(
    ("help", "--help", "-h", "version", "doctor", "uninstall", "use")
)
# The commands of the hand-over, by their noun and verb.
HANDING = frozenset(("session next", "session handoff", "task show", "probe remove"))
CLOSE = "session close"


def rooted(argv: list[str]) -> bool:
    """Whether the command of `argv`, past `--repo`, is `lem` alone or one of the root words."""
    words = words_of(argv)
    return not words or words[0] in ROOT_WORDS


def handing(argv: list[str], environ: Mapping[str, str], slug: str) -> bool:
    """Whether the command of `argv` is one of the hand-over for the task `slug` in the
    session's own checkout."""
    return head_of(argv) in HANDING and own_task(argv, environ, slug) is not None


def own_close(argv: list[str], environ: Mapping[str, str], slug: str) -> bool:
    """Whether the command of `argv` closes the caller's own pane, by the `--session` that the
    close command's own parser reads, for the task `slug` in the session's own checkout."""
    if head_of(argv) != CLOSE:
        return False
    from lem.app.sessions import guarded, log

    given = own_task(argv, environ, slug) or {}
    named = given.get("session")
    return isinstance(named, str) and log.same(named, guarded.pane_of(environ))


def head_of(argv: list[str]) -> str:
    """The noun and the verb of the command of `argv`, past `--repo`, with a space between."""
    return " ".join(words_of(argv)[:2])


def own_task(
    argv: list[str], environ: Mapping[str, str], slug: str
) -> dict[str, object] | None:
    """The parameters of the command of `argv`, read with its own parser, when its slug is
    `slug` and it acts in the session's own checkout; None otherwise."""
    given = given_of(words_of(argv))
    if given is None or given.get("slug") != slug:
        return None
    return given if own_checkout(argv, environ) else None


def given_of(words: list[str]) -> dict[str, object] | None:
    """The parameters of the command `NOUN VERB ARGS...` of `words` as its own Click command
    reads them, with no callback run; None for a word Click does not know."""
    noun, verb = words[:2]
    command = importlib.import_module(f"lem.cli.{noun}.{verb}").COMMAND
    try:
        context = command.make_context(verb, words[2:], resilient_parsing=True)
    except click.ClickException:
        return None
    return dict(context.params)


def own_checkout(argv: list[str], environ: Mapping[str, str]) -> bool:
    """Whether the repository the command of `argv` acts in is the session's own: the root's
    `--repo`, else the working folder, has the main checkout of Claude Code's project, else of
    the working folder."""
    acted = repo_of(argv) or str(Path.cwd())
    return checkout_key(acted) == checkout_key(session_folder(environ))


def session_folder(environ: Mapping[str, str]) -> str:
    """The session's own folder: Claude Code's project, else the working folder."""
    return environ.get("CLAUDE_PROJECT_DIR") or str(Path.cwd())


def checkout_key(folder: str) -> str:
    """The main checkout of `folder`, or its real path outside git or where a file of git
    does not read."""
    try:
        found = where.checkout_of(folder)
    except OSError:
        found = None
    return found or os.path.realpath(folder)
