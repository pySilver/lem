"""When a native CLI supplies its first message as an argument, Codex marks that turn user.

A live CLI that holds this exact rollout and started without a prompt gives independent
evidence for the first turn. A detached daemon or an unfamiliar option cannot give that
evidence. Later turns carry their own native trigger.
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
