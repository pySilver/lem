"""The launch line of a task's session on Claude Code, for the `Harness` port on Claude Code
(`harness_claude`).

The line is the plugin's folder of the session it came from, emptied; on a Mac that runs Lem's own
build of `main`, `LEM_PLUGIN_COMMIT=COMMIT`, the build the session starts on; then `LEM_TASK=SLUG`,
which the `session-start` hook reads, then `claude`, the seat's model and effort, `--plugin-dir`
when the project loads no installed plugin or the Mac runs `main`, the file of the standing texts
with its two flags (below), and the first prompt, `Read BRIEF and follow it.`. Each word is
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

A Claude Code older than `FLOOR` lacks one of those flags and ends at once, and its pane closes
with the error. So the launch, and the Claude Code row of `lem doctor`, read `claude --version`
and refuse below it with the update line (`floor_refusal`).
"""

import re
import shlex
import shutil
import subprocess
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.ports.harness import Seat

AGENT = "claude"
# The plugin's folder of the session the launch comes from, emptied, so that only the new
# session's own `session-start` hook names one: a value inherited from an old session would name
# the old plugin. Set empty, not unset: `env -u` would hide the agent from `sessions/agents.py`,
# which reads the first word after the `NAME=value` words of the line.
UNSET = ("LEM_PLUGIN_ROOT=", "CLAUDE_PLUGIN_ROOT=")
# The commit of the build of `main` a session starts on, which only the launch line writes over a
# value of the session it came from (`hooks/session.py:keep_root` writes it only where it is empty).
STARTED = "LEM_PLUGIN_COMMIT"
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
# The first release of Claude Code that takes both flags above. CHANGELOG.md of
# anthropics/claude-code, read 2026-12-12: 2.1.98 added `--exclude-dynamic-system-prompt-sections`
# ("to print mode"), and 2.1.69 already said that `--append-system-prompt-file` works in an
# interactive session. That 2.1.98 takes the first flag in an interactive session too rests on
# reasoning alone: Lem ran a task session with both only on 2.1.346 (the task's probe,
# 2026-12-11).
FLOOR = (2, 1, 98)
FLOOR_TEXT = ".".join(map(str, FLOOR))
# The release that `claude --version` prints first: `2.1.346 (Claude Code)`.
RELEASE = re.compile(r"(\d+)\.(\d+)\.(\d+)\b")
# How long `claude --version` may take, in seconds (a guess: it answered in 0.17 s and 0.15 s on
# the owner's Mac, 2026-12-11, and a stuck one must not hold the open).
VERSION_WAIT = 10
UPDATE = (
    "the owner updates Claude Code: `brew upgrade --cask claude-code`, or `claude update` for "
    "the native install"
)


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
    seat: Seat,
    brief: Path,
    plugin: Path | None,
    texts: Path,
    commit: str | None = None,
) -> list[str]:
    """The words of the launch line, before their quotes; `texts` is the file of the
    standing texts, and `commit` the build of `main` whose link `plugin` names, on a Mac that
    runs `main`."""
    slug = brief.parent.name
    started = () if commit is None else (f"{STARTED}={commit}",)
    words = [*UNSET, *started, f"LEM_TASK={slug}", AGENT]
    if seat.model:
        words.extend(("--model", seat.model))
    if seat.effort:
        words.extend(("--effort", seat.effort))
    if plugin is not None:
        words.extend(("--plugin-dir", str(plugin)))
    words.extend((TEXTS, str(texts), DYNAMIC))
    words.append(f"Read {brief} and follow it.")
    return words


def floor_refusal(environ: Mapping[str, str]) -> Refusal | None:
    """Why the `claude` first on the PATH of `environ` cannot start a task's session: its
    `claude --version` names a release below `FLOOR`, or none. None at the floor or above, and
    when no `claude` is on that PATH, which `ClaudeHarness.available` says."""
    found = shutil.which(AGENT, path=environ.get("PATH", ""))
    if found is None:
        return None
    said = version_said(found, environ)
    named = RELEASE.match(said or "")
    if named is None:
        told = (
            f"printed {said!r}, which names no release Lem reads"
            if said
            else "failed, or printed no release"
        )
    elif tuple(map(int, named.groups())) >= FLOOR:
        return None
    else:
        told = f"says {named.group(0)}, older than {FLOOR_TEXT}"
    return Refusal(
        "claude-too-old",
        f"`{found} --version` {told}: a task's session starts with {TEXTS} and {DYNAMIC}, "
        f"which Claude Code takes from {FLOOR_TEXT}, and an older one ends at its start",
        UPDATE,
    )


def version_said(claude: str, environ: Mapping[str, str]) -> str | None:
    """The first line `claude --version` printed when it exited 0; None for anything else."""
    try:
        ran = subprocess.run(
            (claude, "--version"),
            capture_output=True,
            text=True,
            check=False,
            timeout=VERSION_WAIT,
            env=dict(environ),
        )
    except OSError, subprocess.TimeoutExpired:
        return None
    lines = ran.stdout.strip().splitlines()
    return lines[0] if lines and not ran.returncode else None
