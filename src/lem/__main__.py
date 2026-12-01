"""The command `lem`: the version check, then the command tree on the arguments it was given.

`help` and `version` answer first, and `doctor` and `uninstall` whatever the versions.
The first word is read past the root's `--repo PATH`. In a session whose
`session-start` hook named Lem's plugin in `LEM_PLUGIN_ROOT`, every other command refuses with
the one line that names the half that is behind, when the plugin and this app are two versions
(the design's part 5), but the few commands of the hand-over after an update (`HANDOVER`). In a
task's session (`LEM_TASK`), the refusal's fix is that hand-over, step by step, in words that
need no stage file: the stage files that session loaded are the old plugin's. Then it starts the
board server when none lives (`board/look.py`).
"""

import os
import sys
from typing import TYPE_CHECKING

import msgspec

from lem.board import look
from lem.cli import lazy
from lem.hooks import versions, where
from lem.kernel import paths
from lem.kernel.envelope import Envelope, Refused

if TYPE_CHECKING:
    from collections.abc import Mapping

# The commands that answer whatever the plugin's version.
UNCHECKED = ("help", "--help", "-h", "version", "doctor", "uninstall")
# The commands of the hand-over after an update, which answer whatever the plugin's version, by
# their first two words and the word each must hold after them, if one: the hand-over itself,
# the close of the session that leaves, the check of its handoff, the read of the record, and the
# end of a builder's span. None of them changes a landing.
HANDOVER = (
    ("session", "next", "--update"),
    ("session", "close", None),
    ("session", "handoff", None),
    ("task", "show", None),
    ("task", "span", "end"),
)
# What follows the owner's update in the line of a task's session: the hand-over, no restart.
GOES_ON = "the task goes on in a fresh session of the same phase"
# The hand-over in a task's session, step by step (`prompts/session.md`, "An update").
STEPS = (
    "this session loaded Lem's plugin of another release, so {slug} goes on in a fresh "
    "session of the same phase, which loads the plugin of this app. A builder or another "
    "subagent does none of this: it ends its work and says in its reply that `lem` refused "
    "for the version. The session's own agent takes these steps, in this order, and runs no "
    "other `lem` command: 1. Wait until each builder, subagent and test run that this session "
    "started has ended, or stop it, and start none. 2. Commit the finished work in the task's "
    "worktree; what is not finished goes into the handoff. 3. Write `handoff.md` in the task "
    "directory (`task directory:` in `session.md`), whole: the first line `task: {slug} · from "
    "PHASE · written: YYYY-MM-DDTHH:MMZ`, PHASE being the task's phase now (shape, build, land "
    "or fast) and the time UTC now; then the headings `## Settled`, `## Open`, `## Next step`, "
    "`## Failed` and `## Changed files`, each with at least one line under it (`none` where "
    "there is nothing), and under `## Changed files` one line for each file this session "
    "changed: a hyphen, its path in backticks, a colon and its status (committed in SHA, not "
    "committed). 4. Run `lem session next {slug} --update`; when it refuses, do what its fix "
    "says, then run it again. 5. Start the command of its `next` in the background, say its "
    "`say` in one line, and stop."
)
RESTART_FIX = "the owner updates the half that is behind and starts the session again"


def words_of(argv: list[str]) -> list[str]:
    """The command's words, past the root's `--repo PATH` or `--repo=PATH`."""
    words = list(argv)
    if words and words[0] == "--repo":
        return words[2:]
    if words and words[0].startswith("--repo="):
        return words[1:]
    return words


def first_word(argv: list[str]) -> str | None:
    """The command's first word, past the root's `--repo PATH` or `--repo=PATH`."""
    words = words_of(argv)
    return words[0] if words else None


def handing_over(words: list[str]) -> bool:
    """Whether the command of `words` is one of the hand-over after an update."""
    head, rest = words[:2], words[2:]
    for group, verb, holds in HANDOVER:
        if head == [group, verb]:
            return holds is None or holds in rest
    return False


def answers(words: list[str]) -> bool:
    """Whether the command of `words` answers whatever the plugin's version."""
    return not words or words[0] in UNCHECKED or handing_over(words)


def refusal(argv: list[str], environ: Mapping[str, str]) -> Envelope | None:
    """The refusal of a command whose session loaded a plugin of another version; in a
    task's session, its fix is the hand-over."""
    plugin = environ.get("LEM_PLUGIN_ROOT", "")
    if not plugin or answers(words_of(argv)):
        return None
    slug = where.slug_of(environ)
    then = versions.RESTART if slug is None else GOES_ON
    line = versions.behind(plugin, str(paths.root()), then)
    if line is None:
        return None
    fix = RESTART_FIX if slug is None else STEPS.format(slug=slug)
    return Envelope(ok=False, refusal=Refused(code="version", why=line, fix=fix))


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
        look.looked(first, os.environ)
    sys.exit(lazy.main(argv))


if __name__ == "__main__":
    main()
