"""The command `lem`: the version check, then the command tree on the arguments it was given.

`help` and `version` answer first, and `doctor`, `uninstall` and `use` whatever the versions.
The first word is read past the root's `--repo PATH`. In a session whose
`session-start` hook named Lem's plugin in `LEM_PLUGIN_ROOT`, every other command refuses with
the one line that names the half that is behind, when the plugin and this app are two versions
(the design's part 5), but the few commands of the hand-over after an update. In a task's session
(`LEM_TASK`, or the owner's own session while a task's shape runs there, found as the hooks find
it), the refusal's fix is that hand-over, step by step (`cli/version_guard.py`). While
this app is Lem's own build of `main` (`hooks/switch.py`), no command refuses for the versions:
every plugin a session of this Mac loaded is then of `main` or of the release, and a merge or a
release commit stops no session (the plan fresh-lem-after-each-merge, decision 5). Then it
starts the board server when none lives (`board/look.py`).
"""

import os
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.board import look
from lem.cli import lazy, version_guard
from lem.hooks import switch, versions, where
from lem.kernel import paths
from lem.kernel.envelope import Envelope, Refused
from lem.launch import repo_of, words_of

if TYPE_CHECKING:
    from collections.abc import Mapping

# The commands that answer whatever the plugin's version.
UNCHECKED = ("help", "--help", "-h", "version", "doctor", "uninstall", "use")
# What follows the owner's update in the line of a task's session: the hand-over, no restart.
GOES_ON = "the task goes on in a fresh session of the same phase"
RESTART_FIX = "the owner updates the half that is behind and starts the session again"


def first_word(argv: list[str]) -> str | None:
    """The command's first word, past the root's `--repo PATH` or `--repo=PATH`."""
    words = words_of(argv)
    return words[0] if words else None


def start_of(argv: list[str]) -> Path:
    """The folder the command starts in: the root's `--repo PATH`, else the working one."""
    named = repo_of(argv)
    return Path.cwd() if named is None else Path(named)


def answers(words: list[str], environ: Mapping[str, str]) -> bool:
    """Whether the command of `words` answers whatever the plugin's version."""
    if not words or words[0] in UNCHECKED:
        return True
    return version_guard.answers(words, version_guard.pane_of(environ))


def on_main(environ: Mapping[str, str]) -> bool:
    """Whether this app is Lem's own build of `main`, where no command refuses for the
    versions."""
    return switch.build_of(str(paths.root()), environ) is not None


def refusal(argv: list[str], environ: Mapping[str, str]) -> Envelope | None:
    """The refusal of a command whose session loaded a plugin of another version; in a
    task's session, its fix is the hand-over (`cli/version_guard.py`)."""
    plugin = environ.get("LEM_PLUGIN_ROOT", "")
    if not plugin or answers(words_of(argv), environ) or on_main(environ):
        return None
    slug = where.slug_of(environ)
    if slug is None and behind(plugin, environ):
        slug = here_task(argv, environ)
    then = versions.RESTART if slug is None else GOES_ON
    line = behind(plugin, environ, then)
    if line is None or version_guard.carries(
        words_of(argv), start_of(argv), slug, environ
    ):
        return None
    fix = RESTART_FIX
    if slug is not None:
        fix = version_guard.fix(start_of(argv), slug, environ)
    return Envelope(ok=False, refusal=Refused(code="version", why=line, fix=fix))


def behind(
    plugin: str, environ: Mapping[str, str], then: str = versions.RESTART
) -> str | None:
    """The version line of the plugin at `plugin`, of the session's agent (`LEM_AGENT`, Claude
    Code when unset), against this app; None when they are one version."""
    agent = environ.get("LEM_AGENT", "claude")
    return versions.behind(plugin, str(paths.root()), then, agent=agent)


def here_task(argv: list[str], environ: Mapping[str, str]) -> str | None:
    """The task whose shape runs in the owner's own session, the session of this command, by
    its agterm session and pane (`hooks/here.py`); read only on the refusal's path."""
    checkout = where.checkout_here({"cwd": str(start_of(argv))}, environ)
    return where.here_slug(checkout, environ) if checkout else None


def main() -> None:
    """Run the command the arguments name, and exit with its code."""
    argv = sys.argv[1:]
    refused = refusal(argv, os.environ)
    if refused is not None:
        sys.stdout.buffer.write(msgspec.json.encode(refused))
        sys.stdout.buffer.write(b"\n")
        sys.exit(1)
    first = first_word(argv)
    if first in dict(lazy.ROOT.table):
        look.looked(words_of(argv), os.environ)
    sys.exit(lazy.main(argv))


if __name__ == "__main__":
    main()
