"""The launch line of a task's session on Claude Code, for the `Harness` port on Claude Code
(`harness_claude`).

The line is the plugin's folder of the session it came from, emptied, `LEM_TASK=SLUG`, which the
`session-start` hook reads, then `claude`, the seat's model and effort, `--plugin-dir` when the
project loads no installed plugin, and the first prompt, `Read BRIEF and follow it.`. Each word is
quoted for sh, zsh and fish alike: bare when it needs no quote, in double quotes when it holds
nothing those read inside them, so that the usual line stays readable in agterm's tree.

The line sets no number for the session's compaction, and Claude Code compacts it at its own
(the owner, 2026-12-07: "Lets not be smarter than model providers here"). A `[handoff]` table that
a machine's file still holds loads and does nothing (`settings/machine.py:Handoff`).

Before the first prompt come the file of the standing texts, which Claude Code puts at the end of
the session's system prompt (`--append-system-prompt-file`, `claude_texts`), and
`--exclude-dynamic-system-prompt-sections`, which moves the folder, the environment, the memory
paths and the git status out of the system prompt into the first message, so that a commit
between two launches does not change the prefix the cache keeps. The first prompt stays the
transcript's first `user` record whole (Claude Code 2.1.346, the probe of the task
standing-texts-in-the-system-prompt, 2026-12-11), so `claude_transcript.LAUNCH` still reads it.
"""

import re
import shlex
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.harness import Seat

AGENT = "claude"
# The plugin's folder of the session the launch comes from, emptied, so that only the new
# session's own `session-start` hook names one: a value inherited from an old session would name
# the old plugin. Set empty, not unset: `env -u` would hide the agent from `sessions/agents.py`,
# which reads the first word after the `NAME=value` words of the line.
UNSET = ("LEM_PLUGIN_ROOT=", "CLAUDE_PLUGIN_ROOT=")
# A backslash or a line break: no quote carries it to every login shell (fish reads a
# backslash inside quotes as an escape).
UNQUOTABLE = re.compile(r"[\\\n]")
# What sh, zsh and fish read inside double quotes.
DOUBLE_QUOTED = re.compile(r"[\"$`\\]")
# The flag that names the file of the standing texts, and the one that keeps the per-machine
# sections out of the system prompt; Claude Code 2.1.346 takes both (the task's probe,
# 2026-12-11).
TEXTS = "--append-system-prompt-file"
DYNAMIC = "--exclude-dynamic-system-prompt-sections"


def shell_word(word: str) -> str:
    """`word` as one word of sh, zsh and fish alike; refused when no quote carries it."""
    if UNQUOTABLE.search(word):
        raise Refusal(
            "unquotable",
            f"{word!r} holds a backslash or a line break, which the launch line cannot "
            "carry to every login shell",
            "the owner moves the folder, or writes the seat, without them",
        )
    if shlex.quote(word) == word:
        return word
    return shlex.quote(word) if DOUBLE_QUOTED.search(word) else f'"{word}"'


def launch_words(
    seat: Seat, brief: Path, plugin: Path | None, texts: Path
) -> list[str]:
    """The words of the launch line, before their quotes; `texts` is the file of the
    standing texts."""
    slug = brief.parent.name
    words = [*UNSET, f"LEM_TASK={slug}", AGENT]
    if seat.model:
        words.extend(("--model", seat.model))
    if seat.effort:
        words.extend(("--effort", seat.effort))
    if plugin is not None:
        words.extend(("--plugin-dir", str(plugin)))
    words.extend((TEXTS, str(texts), DYNAMIC))
    words.append(f"Read {brief} and follow it.")
    return words
