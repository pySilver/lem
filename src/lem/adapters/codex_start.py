"""When a native CLI supplies its first message as an argument, Codex marks that turn user.

A live CLI that holds this exact rollout and started without a prompt gives independent
evidence for the first turn. A detached daemon or an unfamiliar option cannot give that
evidence. Later turns carry their own native trigger.

The command line of the nearest `codex` above this process (`nearest_codex`) and its subcommand
(`subcommand`) tell a command that the owner's CLI runs from one that Codex's shared daemon,
`codex app-server`, runs for any client, as the mailbox recipe's `is_codex_daemon` tells them.
"""

from functools import partial
from pathlib import Path

import psutil

SWITCHES = frozenset(("--no-daemon", "--no-alt-screen", "--search", "--approve-for-me"))
OPTIONS = frozenset(
    (
        "-C",
        "--cd",
        "-m",
        "--model",
        "-s",
        "--sandbox",
        "-a",
        "--ask-for-approval",
        "-c",
        "--config",
        "--enable",
        "--disable",
        "-p",
        "--profile",
        "--add-dir",
    )
)
# Codex's global options that take a value, which comes before its subcommand: OPTIONS, and those
# the mailbox recipe's `CODEX_VALUE_FLAGS` names beside them.
VALUED = OPTIONS | frozenset(
    ("--remote", "--remote-auth-token-env", "-i", "--image", "--local-provider")
)


def without_prompt(command: list[str]) -> bool:
    """Accept only an interactive invocation whose entire option list we understand."""
    if not command or Path(command[0]).name != "codex":
        return False
    words = iter(command[1:])
    for word in words:
        if word in SWITCHES:
            continue
        if word not in OPTIONS or next(words, None) is None:
            return False
    return True


def owns(process: psutil.Process, path: Path) -> bool:
    """Read arguments only for a Codex process that holds the requested file open."""
    try:
        return holds_without_prompt(process, path)
    except OSError, psutil.Error:
        return False


def holds_without_prompt(process: psutil.Process, path: Path) -> bool:
    """A later CLI can resume an older thread. Its process cannot attest the first prompt."""
    if process.name() != "codex":
        return False
    birth = getattr(path.stat(), "st_birthtime", None)
    if birth is None or process.create_time() > birth:
        return False
    seen = (Path(opened.path) for opened in process.open_files())
    return path in seen and without_prompt(process.cmdline())


def typed_first(path: Path) -> bool:
    """Whether a live CLI started without a prompt and holds this canonical rollout."""
    try:
        return held_by_cli(path.resolve())
    except OSError, psutil.Error:
        return False


def held_by_cli(path: Path) -> bool:
    """Check only the native processes that can own this rollout."""
    matches = partial(owns, path=path)
    return any(map(matches, psutil.process_iter()))


def nearest_codex() -> tuple[str, ...] | None:
    """The command line of the nearest ancestor of this process named `codex`; None when no
    ancestor has that name, or the process tree does not read."""
    try:
        return codex_above(psutil.Process())
    except OSError, psutil.Error:
        return None


def codex_above(process: psutil.Process) -> tuple[str, ...] | None:
    """The command line of the nearest ancestor of `process` named `codex`, or None."""
    for parent in process.parents():
        if parent.name() == "codex":
            return tuple(parent.cmdline())
    return None


def subcommand(command: tuple[str, ...]) -> str:
    """The first word of a `codex` command line after its global options and their values
    (`app-server` for the shared daemon); empty for none, the interactive CLI."""
    words = iter(command[1:])
    for word in words:
        if not word.startswith("-"):
            return word
        if word in VALUED:
            next(words, None)
    return ""
