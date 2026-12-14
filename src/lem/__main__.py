"""The command `lem`: the command tree on the arguments it was given.

No command refuses for the versions of the plugin a session loaded and of this app (the plan
live-sessions-take-a-new-release-without-a-stop, task 1, on the owner's word of 2026-12-13: "a new
release should not block the work of ongoing tasks"). A session whose plugin is older than the app
runs on, and takes the new release at a reload or at its next phase; one whose plugin is newer
runs every command the app has, and only a word the app lacks ends as Click's usage error, with
the older app's line after it (`cli/older_app.py`). Lem's own build of `main` (`hooks/switch.py`)
runs the same way. `refusal` is the one place a command is refused before its dispatch: only in
a task's session whose hooks no longer reach this app, since an update removed the folder they run
(`cli/plugin_gone.py`), with the hand-over to a fresh session. Then, for a command of the tree,
read past the root's `--repo PATH`, it starts the board server when none lives (`board/look.py`).
"""

import os
import sys
from typing import TYPE_CHECKING

import msgspec

from lem.board import look
from lem.cli import lazy, plugin_gone
from lem.launch import words_of

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.kernel.envelope import Envelope


def first_word(argv: list[str]) -> str | None:
    """The command's first word, past the root's `--repo PATH` or `--repo=PATH`."""
    words = words_of(argv)
    return words[0] if words else None


def refusal(argv: list[str], environ: Mapping[str, str]) -> Envelope | None:
    """The refusal of the command `argv` in the session of `environ` before its dispatch,
    whatever the versions of the session's plugin and of this app: only in a task's session
    whose hooks no longer reach this app (`cli/plugin_gone.py`)."""
    return plugin_gone.refusal(argv, environ)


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
