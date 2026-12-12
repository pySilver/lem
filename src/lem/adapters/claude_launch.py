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

After `LEM_TASK=SLUG` and before `claude`, the line also sets
`CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL=1h` (`SUBAGENT_CACHE`), so that the session's builders,
testers and writers keep their prompt cache for one hour, not five minutes, and a wait for a test
run under an hour costs no new cache write. Claude Code 2.1.346, read on the owner's Mac on
2026-12-12, names the variable for "subagents, workflows, background and helper requests", and it
takes precedence over the settings key `subagentPromptCacheTtl`. Its source is the count of
2026-12-12 (`.claude/reviews/2026-12-12/cache-and-gate/results.md`): a builder's test run waited a
median of 14 minutes at the gate, and 628 cache misses of builders, testers and writers came after
such a wait.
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
# The prompt cache's life for the session's subagents (the module docstring says why). It stands
# among the `NAME=value` words, before `claude`.
SUBAGENT_CACHE = "CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL=1h"
# A backslash or a line break: no quote carries it to every login shell (fish reads a
# backslash inside quotes as an escape).
UNQUOTABLE = re.compile(r"[\\\n]")
# What sh, zsh and fish read inside double quotes.
DOUBLE_QUOTED = re.compile(r"[\"$`\\]")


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


def launch_words(seat: Seat, brief: Path, plugin: Path | None) -> list[str]:
    """The words of the launch line, before their quotes."""
    slug = brief.parent.name
    words = [*UNSET, f"LEM_TASK={slug}", SUBAGENT_CACHE, AGENT]
    if seat.model:
        words.extend(("--model", seat.model))
    if seat.effort:
        words.extend(("--effort", seat.effort))
    if plugin is not None:
        words.extend(("--plugin-dir", str(plugin)))
    words.append(f"Read {brief} and follow it.")
    return words
